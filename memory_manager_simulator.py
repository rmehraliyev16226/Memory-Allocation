import argparse
import os
from dataclasses import dataclass


# ==================================================
# One block in memory
# A block can be either:
# 1) a process
# 2) a free hole
# ==================================================
@dataclass
class Block:
    start: int
    size: int
    pid: str = None
    prev: "Block" = None
    next: "Block" = None

    def is_hole(self):
        return self.pid is None

    def end(self):
        return self.start + self.size - 1

    def show(self):
        if self.is_hole():
            return f"HOLE({self.size}MB)"
        return f"{self.pid}({self.size}MB)"


# ==================================================
# Memory manager using linked list
# ==================================================
class MemoryManager:
    def __init__(self, memory_size, algorithm, log_file):
        self.algorithm = algorithm
        self.log_file = log_file

        # Initially, whole memory is one hole
        self.head = Block(0, memory_size)

        self.processes = {}
        self.last_pos = self.head  # used for next fit

        self.failed = 0
        self.logs = []

    # Traverse memory blocks
    def blocks(self):
        cur = self.head
        while cur:
            yield cur
            cur = cur.next

    # Allocate memory
    def allocate(self, pid, size):
        if pid in self.processes:
            self.write_log(f"ALLOCATE {pid} {size}MB -> FAILED (already exists)")
            return

        hole = self.find_hole(size)
        if hole is None:
            self.failed += 1
            self.write_log(f"ALLOCATE {pid} {size}MB -> FAILED (no hole)")
            return

        block = self.insert_process(hole, pid, size)
        self.processes[pid] = block
        self.write_log(f"ALLOCATE {pid} {size}MB -> SUCCESS")

    # Free process
    def free(self, pid):
        block = self.processes.get(pid)
        if block is None:
            self.write_log(f"TERMINATE {pid} -> FAILED (not found)")
            return

        block.pid = None
        del self.processes[pid]

        merged = self.merge(block)
        if self.algorithm == "next_fit":
            self.last_pos = merged

        self.write_log(f"TERMINATE {pid} -> SUCCESS")

    # Find hole based on algorithm
    def find_hole(self, size):
        holes = [b for b in self.blocks() if b.is_hole() and b.size >= size]

        if self.algorithm == "first_fit":
            return holes[0] if holes else None

        if self.algorithm == "best_fit":
            return min(holes, key=lambda b: b.size) if holes else None

        if self.algorithm == "worst_fit":
            return max(holes, key=lambda b: b.size) if holes else None

        # next fit
        start = self.last_pos
        cur = start
        while True:
            if cur.is_hole() and cur.size >= size:
                return cur
            cur = cur.next if cur.next else self.head
            if cur == start:
                return None

    # Insert process into hole
    def insert_process(self, hole, pid, size):
        if hole.size == size:
            hole.pid = pid
            if self.algorithm == "next_fit":
                self.last_pos = hole.next if hole.next else self.head
            return hole

        new_hole = Block(hole.start + size, hole.size - size, None, hole, hole.next)
        if hole.next:
            hole.next.prev = new_hole

        hole.next = new_hole
        hole.size = size
        hole.pid = pid

        if self.algorithm == "next_fit":
            self.last_pos = new_hole

        return hole

    # Merge holes
    def merge(self, block):
        cur = block

        if cur.prev and cur.prev.is_hole():
            left = cur.prev
            left.size += cur.size
            left.next = cur.next
            if cur.next:
                cur.next.prev = left
            cur = left

        if cur.next and cur.next.is_hole():
            right = cur.next
            cur.size += right.size
            cur.next = right.next
            if right.next:
                right.next.prev = cur

        if cur.prev is None:
            self.head = cur

        return cur

    # Show memory layout
    def memory_state(self):
        return " -> ".join([f"[{b.start}-{b.end()}: {b.show()}]" for b in self.blocks()])

    # Metrics
    def metrics(self):
        holes = [b.size for b in self.blocks() if b.is_hole()]
        total = sum(holes)
        largest = max(holes) if holes else 0
        count = len(holes)

        ext = 0
        if total > 0:
            ext = round(1 - largest / total, 4)

        return {
            "total_free": total,
            "largest_hole": largest,
            "hole_count": count,
            "external_fragmentation_ratio": ext,
            "failed_allocations": self.failed,
            "allocated_processes": len(self.processes),
        }

    # Logging
    def write_log(self, action):
        m = self.metrics()
        text = (
            f"{action}\n"
            f"Memory State: {self.memory_state()}\n"
            f"Free={m['total_free']}MB, LargestHole={m['largest_hole']}MB, "
            f"Holes={m['hole_count']}, ExtFrag={m['external_fragmentation_ratio']}\n\n"
        )

        self.logs.append(text)
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(text)


# ==================================================
# Load workload from file ONLY (no sample)
# ==================================================
def load_workload(path):
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]


# Run simulation

def run(memory_size, algo, commands, log_file):
    m = MemoryManager(memory_size, algo, log_file)

    for cmd in commands:
        parts = cmd.split()
        if parts[0] == "ALLOC":
            m.allocate(parts[1], int(parts[2]))
        elif parts[0] == "FREE":
            m.free(parts[1])

    return m


# Print results

def print_results(results):
    print("Algorithm Comparison")
    print("=" * 30)
    for algo, data in results.items():
        print(f"\n{algo}")
        for k, v in data.items():
            print(f"  {k}: {v}")


# Save results

def save_results(results, path):
    with open(path, "w", encoding="utf-8") as f:
        f.write("Algorithm Comparison\n")
        f.write("=" * 30 + "\n\n")
        for algo, data in results.items():
            f.write(f"{algo}\n")
            for k, v in data.items():
                f.write(f"  {k}: {v}\n")
            f.write("\n")


# ==================================================
# Main
# ==================================================

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--memory", type=int, default=256)
    parser.add_argument("--algorithm", default="first_fit",
                        choices=["first_fit", "next_fit", "best_fit", "worst_fit", "all"])
    parser.add_argument("--input", type=str, required=True)
    args = parser.parse_args()

    # Must provide workload file
    commands = load_workload(args.input)

    os.makedirs("output", exist_ok=True)

    if args.algorithm == "all":
        results = {}
        for algo in ["first_fit", "next_fit", "best_fit", "worst_fit"]:
            log_file = f"output/{algo}_log.txt"
            with open(log_file, "w", encoding="utf-8") as f:
                f.write(f"Memory Allocation Simulation Log ({algo})\n\n")

            manager = run(args.memory, algo, commands, log_file)
            results[algo] = manager.metrics()

        save_results(results, "output/comparison.txt")
        print_results(results)
        print("\nFiles saved in output folder.")

    else:
        log_file = f"output/{args.algorithm}_log.txt"
        with open(log_file, "w", encoding="utf-8") as f:
            f.write(f"Memory Allocation Simulation Log ({args.algorithm})\n\n")

        manager = run(args.memory, args.algorithm, commands, log_file)

        for entry in manager.logs:
            print(entry, end="")

        print_results({args.algorithm: manager.metrics()})
        print(f"\nLog file saved to: {log_file}")


if __name__ == "__main__":
    main()
