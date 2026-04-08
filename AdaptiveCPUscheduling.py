import statistics

class Process:
    def __init__(self, pid, burst_time, arrival_time=0, priority=1):
        self.pid = pid
        self.burst_time = burst_time
        self.arrival_time = arrival_time
        self.priority = priority

# --- Scheduling Algorithms ---

def fcfs(processes):
    time = 0
    waiting_times, turnaround_times = [], []
    details = []
    for p in processes:
        if time < p.arrival_time:
            time = p.arrival_time
        waiting = time - p.arrival_time
        turnaround = waiting + p.burst_time
        waiting_times.append(waiting)
        turnaround_times.append(turnaround)
        details.append((p.pid, waiting, turnaround))
        time += p.burst_time
    return statistics.mean(waiting_times), statistics.mean(turnaround_times), details

def sjf(processes):
    time = 0
    waiting_times, turnaround_times = [], []
    details = []
    ready = []
    procs = sorted(processes, key=lambda x: x.arrival_time)
    while procs or ready:
        while procs and procs[0].arrival_time <= time:
            ready.append(procs.pop(0))
        if ready:
            ready.sort(key=lambda x: x.burst_time)
            p = ready.pop(0)
            waiting = time - p.arrival_time
            turnaround = waiting + p.burst_time
            waiting_times.append(waiting)
            turnaround_times.append(turnaround)
            details.append((p.pid, waiting, turnaround))
            time += p.burst_time
        else:
            time += 1
    return statistics.mean(waiting_times), statistics.mean(turnaround_times), details

def priority_scheduling(processes):
    time = 0
    waiting_times, turnaround_times = [], []
    details = []
    ready = []
    procs = sorted(processes, key=lambda x: x.arrival_time)
    while procs or ready:
        while procs and procs[0].arrival_time <= time:
            ready.append(procs.pop(0))
        if ready:
            ready.sort(key=lambda x: x.priority)
            p = ready.pop(0)
            waiting = time - p.arrival_time
            turnaround = waiting + p.burst_time
            waiting_times.append(waiting)
            turnaround_times.append(turnaround)
            details.append((p.pid, waiting, turnaround))
            time += p.burst_time
        else:
            time += 1
    return statistics.mean(waiting_times), statistics.mean(turnaround_times), details

def round_robin(processes, quantum):
    time = 0
    waiting_times, turnaround_times = {}, {}
    details = []
    queue = [(p, p.burst_time) for p in processes]
    while queue:
        p, remaining = queue.pop(0)
        executed = min(quantum, remaining)
        time += executed
        remaining -= executed
        if remaining > 0:
            queue.append((p, remaining))
        else:
            turnaround_times[p.pid] = time - p.arrival_time
            waiting_times[p.pid] = turnaround_times[p.pid] - p.burst_time
            details.append((p.pid, waiting_times[p.pid], turnaround_times[p.pid]))
    return statistics.mean(waiting_times.values()), statistics.mean(turnaround_times.values()), details

def adaptive_round_robin(processes, base_quantum=4):
    time = 0
    waiting_times, turnaround_times = {}, {}
    details = []
    queue = [(p, p.burst_time) for p in processes]
    quantum = base_quantum

    while queue:
        # Adjust quantum dynamically based on average remaining burst
        avg_remaining = sum(rem for _, rem in queue) / len(queue)
        quantum = max(2, int(avg_remaining / 2))  # keep at least 2

        p, remaining = queue.pop(0)
        executed = min(quantum, remaining)
        time += executed
        remaining -= executed

        if remaining > 0:
            queue.append((p, remaining))
        else:
            turnaround_times[p.pid] = time - p.arrival_time
            waiting_times[p.pid] = turnaround_times[p.pid] - p.burst_time
            # Store quantum used for this process’s last slice
            details.append((p.pid, waiting_times[p.pid], turnaround_times[p.pid], quantum))

    return statistics.mean(waiting_times.values()), statistics.mean(turnaround_times.values()), details

# --- Evaluation Framework ---

def evaluate(processes, quantum):
    results = {}
    results["FCFS"] = fcfs(processes)
    results["SJF"] = sjf(processes)
    results["Priority"] = priority_scheduling(processes)
    results["Round Robin"] = round_robin(processes, quantum)
    results["Adaptive RR"] = adaptive_round_robin(processes, quantum)

    print("\n{:<12}{:<10}{:<15}".format("Algorithm", "Avg Wait", "Avg Turnaround"))
    for algo, (w, t, _) in results.items():
        print("{:<12}{:<10.2f}{:<15.2f}".format(algo, w, t))

    # Suggest best algorithm by lowest average waiting time
    best_algo = min(results.items(), key=lambda x: x[1][0])
    print(f"\nSuggested Best Algorithm (lowest avg wait): {best_algo[0]}")

    # Keep asking until user exits
    while True:
        choice = input("\nEnter the algorithm name to see detailed results (or type 'exit' to quit): ")
        if choice.lower() == "exit":
            print("Exiting detailed results view.")
            break
        elif choice in results:
            print(f"\nDetailed results for {choice}:")
            if choice == "Adaptive RR":
                print("PID\tWait\tTurnaround\tQuantum Used")
                for pid, wait, turnaround, quantum in results[choice][2]:
                    print(f"{pid}\t{wait}\t{turnaround}\t\t{quantum}")
            else:
                print("PID\tWait\tTurnaround")
                for pid, wait, turnaround in results[choice][2]:
                    print(f"{pid}\t{wait}\t{turnaround}")
        else:
            print("Invalid choice. Please enter FCFS, SJF, Priority, Round Robin, Adaptive RR, or 'exit'.")

# --- User Input ---
def main():
    n = int(input("Enter number of processes: "))
    processes = []
    for i in range(n):
        pid = input(f"\nEnter Process ID for P{i+1}: ")
        burst = int(input("Enter Burst Time: "))
        arrival = int(input("Enter Arrival Time: "))
        priority = int(input("Enter Priority (lower = higher priority): "))
        processes.append(Process(pid, burst, arrival, priority))

    quantum = int(input("\nEnter base time quantum for Round Robin: "))
    evaluate(processes, quantum)

if __name__ == "__main__":
    main()
