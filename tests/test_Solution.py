from numpy.testing import assert_, assert_equal

from pyjobshop.Model import Model
from pyjobshop.ProblemData import (
    Job,
    Machine,
    Mode,
    Objective,
    ProblemData,
    Task,
)
from pyjobshop.Solution import ScheduledJob, ScheduledTask, Solution


def test_task_data_attributes():
    """
    Tests the attributes of ScheduledTask.
    """
    task = ScheduledTask(mode=0, resources=[0], start=1, end=3)
    assert_equal(task.duration, 2)
    assert_equal(task.processing, 2)
    assert_equal(task.idle, 0)
    assert_equal(task.breaks, 0)
    assert_equal(task.present, True)

    # Test with idle and breaks: processing time should be less.
    task = ScheduledTask(
        mode=0, resources=[0], start=1, end=10, idle=2, breaks=3
    )
    assert_equal(task.processing, 4)

    # Test with present=False.
    task = ScheduledTask(mode=0, resources=[0], start=0, end=0, present=False)
    assert_equal(task.present, False)


def test_job_data_attributes():
    """
    Tests the attributes of ScheduledJob.
    """
    job = ScheduledJob(start=1, end=3)

    assert_equal(job.duration, 2)
    assert_equal(job.flow_time, 3)  # release_date = 0
    assert_equal(job.is_tardy, False)  # due_date = None
    assert_equal(job.tardiness, 0)  # due_date = None
    assert_equal(job.earliness, 0)  # due_date = None

    # Test with release date and due date set explicitly.
    job = ScheduledJob(start=1, end=3, release_date=1, due_date=2)

    assert_equal(job.flow_time, 2)
    assert_equal(job.is_tardy, True)
    assert_equal(job.tardiness, 1)
    assert_equal(job.earliness, 0)

    # Also test non-negative earliness.
    job = ScheduledJob(start=1, end=3, release_date=1, due_date=4)
    assert_equal(job.earliness, 1)


def test_job_data_absent_zero_attributes():
    """
    Tests that an absent job (i.e., without present tasks) has the correct
    zero attributes.
    """
    job = ScheduledJob(start=0, end=0, present=False)

    assert_equal(job.duration, 0)
    assert_equal(job.flow_time, 0)
    assert_equal(job.is_tardy, False)
    assert_equal(job.tardiness, 0)
    assert_equal(job.earliness, 0)


def test_solution_eq(small):
    """
    Tests the equality comparison of solutions.
    """
    tasks = [ScheduledTask(0, [0], 0, 1), ScheduledTask(0, [0], 1, 3)]
    sol = Solution(small, tasks)
    assert_equal(sol, Solution(small, tasks))

    other = [*tasks, ScheduledTask(0, [0], 3, 4)]
    assert_(sol != Solution(small, other))


def test_solution_makespan(small):
    """
    Tests the makespan calculation of a solution.
    """
    tasks = [ScheduledTask(0, [0], 0, 0), ScheduledTask(0, [1], 0, 100)]
    sol = Solution(small, tasks)

    assert_equal(sol.makespan, 100)


def test_solution_empty(small):
    """
    Tests that an empty solution is handled correctly.
    """
    sol = Solution(small, [])

    assert_equal(sol.tasks, [])
    assert_equal(sol.jobs, [])
    assert_equal(sol.makespan, 0)
    assert_equal(sol.tardy_jobs, 0)
    assert_equal(sol.total_flow_time, 0)
    assert_equal(sol.total_tardiness, 0)
    assert_equal(sol.total_earliness, 0)
    assert_equal(sol.max_tardiness, 0)
    assert_equal(sol.total_setup_time, 0)
    assert_equal(sol.objective, 0)


def test_solution_job_data():
    """
    Test that job data is correctly computed from the task data.
    """
    jobs = [
        Job(weight=3, release_date=1, due_date=3, tasks=[0]),
        Job(weight=1, release_date=0, due_date=4, tasks=[1]),
    ]
    tasks = [Task(job=0), Task(job=1)]
    modes = [
        Mode(task=0, resources=[0], duration=2),
        Mode(task=1, resources=[0], duration=2),
    ]

    data = ProblemData(
        jobs=jobs,
        tasks=tasks,
        modes=modes,
        resources=[Machine()],
        objective=Objective(),
    )

    task_data = [
        ScheduledTask(mode=0, resources=[0], start=2, end=4),
        ScheduledTask(mode=1, resources=[0], start=0, end=2),
    ]
    solution = Solution(data, task_data)
    assert_equal(len(solution.jobs), 2)

    job1_data = solution.jobs[0]
    assert_equal(job1_data.start, 2)
    assert_equal(job1_data.end, 4)
    assert_equal(job1_data.flow_time, 3)
    assert_equal(job1_data.tardiness, 1)
    assert_equal(job1_data.earliness, 0)
    assert_equal(job1_data.is_tardy, True)

    job2_data = solution.jobs[1]
    assert_equal(job2_data.start, 0)
    assert_equal(job2_data.end, 2)
    assert_equal(job2_data.flow_time, 2)
    assert_equal(job2_data.tardiness, 0)
    assert_equal(job2_data.earliness, 2)
    assert_equal(job2_data.is_tardy, False)


def test_solution_job_data_absent_tasks():
    """
    Tests that job data with some absent tasks is correctly computed.
    """
    jobs = [Job(weight=1, due_date=1, tasks=[0, 1])]
    tasks = [Task(job=0), Task(job=0, optional=True)]
    modes = [
        Mode(task=0, resources=[0], duration=2),
        Mode(task=1, resources=[0], duration=2),
    ]

    data = ProblemData(
        jobs=jobs,
        tasks=tasks,
        modes=modes,
        resources=[Machine()],
        objective=Objective(),
    )

    task_data = [
        ScheduledTask(mode=0, resources=[0], start=0, end=2),
        # Second task is absent so it should be ignored in job data,
        # despite having scheduling data (for whatever reason).
        ScheduledTask(mode=0, resources=[], start=0, end=8, present=False),
    ]
    solution = Solution(data, task_data)
    assert_equal(len(solution.jobs), 1)

    job1_data = solution.jobs[0]
    assert_equal(job1_data.start, 0)
    assert_equal(job1_data.end, 2)
    assert_equal(job1_data.flow_time, 2)
    assert_equal(job1_data.tardiness, 1)
    assert_equal(job1_data.earliness, 0)
    assert_equal(job1_data.is_tardy, True)


def test_solution_objective_components():
    """
    Test that objective components are correctly calculated.
    """
    jobs = [
        Job(weight=3, release_date=1, due_date=3, tasks=[0]),
        Job(weight=1, release_date=0, due_date=4, tasks=[1]),
    ]
    tasks = [Task(job=0), Task(job=1)]
    modes = [
        Mode(task=0, resources=[0], duration=2),
        Mode(task=1, resources=[0], duration=2),
    ]

    data = ProblemData(
        jobs=jobs,
        tasks=tasks,
        modes=modes,
        resources=[Machine()],
        objective=Objective(2, 2, 2, 2, 2, 2, 0),
    )

    task_data = [
        ScheduledTask(mode=0, resources=[0], start=2, end=4),
        ScheduledTask(mode=1, resources=[0], start=0, end=2),
    ]
    solution = Solution(data, task_data)

    assert_equal(solution.makespan, 4)
    assert_equal(solution.tardy_jobs, 3)  # 3*1 + 1*0 = 3
    assert_equal(solution.total_flow_time, 11)  # 3*3 + 1*2 = 11
    assert_equal(solution.total_tardiness, 3)  # 3*1 + 1*0 = 3
    assert_equal(solution.total_earliness, 2)  # 3*0 + 1*2 = 2
    assert_equal(solution.max_tardiness, 3)  # max(3*1, 1*0) = 3
    assert_equal(solution.total_setup_time, 0)

    assert_equal(solution.objective, 52)


def test_solution_total_setup_time():
    """
    Test that the total setup time of the solution is correctly calculated.
    """
    model = Model()
    machine = model.add_machine()
    task1, task2 = [model.add_task() for _ in range(2)]

    for task in [task1, task2]:
        model.add_mode(task, machine, duration=1)

    model.add_setup_time(machine, task1, task2, duration=5)
    model.set_objective(weight_total_setup_time=2)

    sol_tasks = [ScheduledTask(0, [0], 0, 1), ScheduledTask(0, [0], 6, 7)]
    solution = Solution(model.data(), sol_tasks)

    assert_equal(solution.total_setup_time, 5)
    assert_equal(solution.objective, 10)


def test_setup_time_only_counts_consecutive_tasks_per_machine():
    model = Model()
    m1, m2 = model.add_machine(), model.add_machine()
    a, b, c, d, e = [model.add_task() for _ in range(5)]
    for task, machine in zip([a, b, c, d, e], [m1, m2, m1, m2, m1]):
        model.add_mode(task, machine, duration=1)

    model.add_setup_time(m1, c, a, duration=3)
    model.add_setup_time(m1, c, e, duration=8)  # Not consecutive.
    model.add_setup_time(m1, a, c, duration=2)  # Opposite direction.
    model.add_setup_time(m2, b, d, duration=4)
    model.set_objective(weight_total_setup_time=2)
    tasks = [
        ScheduledTask(0, [0], 4, 5),
        ScheduledTask(1, [1], 0, 1),
        ScheduledTask(2, [0], 0, 1),
        ScheduledTask(3, [1], 5, 6),
        ScheduledTask(4, [0], 10, 11),
    ]
    solution = Solution(model.data(), tasks)
    assert solution.total_setup_time == 7
    assert solution.objective == 14
    assert isinstance(solution.objective, int)
