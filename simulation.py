import simpy
import random

class Process:
    def __init__(self, env, pid, processes, log):
        self.env = env
        self.pid = pid
        self.clock = 0
        self.queue = []
        self.processes = processes
        self.replies = 0
        self.log = log

    def request_cs(self):
        yield self.env.timeout(random.randint(1, 3))

        self.clock += 1
        timestamp = self.clock
        self.queue.append((timestamp, self.pid))

        self.log.append(f"{self.env.now}: P{self.pid} REQUEST (ts={timestamp})")

        for p in self.processes:
            if p.pid != self.pid:
                self.env.process(p.receive_request(timestamp, self.pid))

        self.replies = 0

        while self.replies < len(self.processes) - 1:
            yield self.env.timeout(1)

        while sorted(self.queue)[0] != (timestamp, self.pid):
            yield self.env.timeout(1)

        yield self.env.process(self.critical_section())

        for p in self.processes:
            if p.pid != self.pid:
                self.env.process(p.receive_release(self.pid))

    def receive_request(self, timestamp, pid):
        yield self.env.timeout(random.randint(1, 3))

        self.clock = max(self.clock, timestamp) + 1
        self.queue.append((timestamp, pid))

        self.log.append(
            f"{self.env.now}: P{self.pid} received REQUEST from P{pid}"
        )

        for p in self.processes:
            if p.pid == pid:
                p.replies += 1

    def receive_release(self, pid):
        yield self.env.timeout(1)

        self.queue = [q for q in self.queue if q[1] != pid]

        self.log.append(f"{self.env.now}: P{self.pid} received RELEASE from P{pid}")

    def critical_section(self):
        self.log.append(f"{self.env.now}: P{self.pid} ENTER CS")
        yield self.env.timeout(2)
        self.log.append(f"{self.env.now}: P{self.pid} EXIT CS")


def run_simulation(n):
    env = simpy.Environment()
    log = []

    processes = []
    for i in range(n):
        processes.append(Process(env, i, [], log))

    for p in processes:
        p.processes = processes

    for p in processes:
        env.process(p.request_cs())

    env.run(until=50)

    return log