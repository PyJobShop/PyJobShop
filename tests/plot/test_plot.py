from matplotlib.pyplot import subplots
from matplotlib.testing.decorators import image_comparison as img_comp

from pyjobshop import Model, ScheduledTask, Solution
from pyjobshop import solve as _solve
from pyjobshop.plot import (
    plot_machine_gantt,
    plot_resource_usage,
    plot_task_gantt,
)
from pyjobshop.plot.plot_resource_usage import _compute_usage
from tests.utils import read

IMG_KWARGS = {
    "remove_text": True,
    "tol": 8,
    "extensions": ["png"],
    "style": "mpl20",
}


@img_comp(["plot_machine_gantt"], **IMG_KWARGS)
def test_plot_machine_gantt():
    data = read("data/small.fjs")
    result = solve(data)
    sol = result.best

    plot_machine_gantt(sol, data)


@img_comp(["plot_machine_gantt_breaks"], **IMG_KWARGS)
def test_plot_machine_gantt_breaks():
    """
    Tests that breaks are correctly plotted in the Gantt chart.
    """
    model = Model()
    machine = model.add_machine(breaks=[(0, 2)])
    renewable = model.add_renewable(1, breaks=[(3, 4)])
    model.add_consumable(1)
    task = model.add_task()
    model.add_mode(task, [machine, renewable], duration=2, demands=[0, 1])

    # Task overlaps with break, but that's OK.
    sol = Solution(model.data(), [ScheduledTask(0, [0, 1], 2, 4)])

    # This only plots the machine and renewable resource.
    plot_machine_gantt(sol, model.data(), resources=[0, 1])


@img_comp(["plot_resource_usage"], **IMG_KWARGS)
def test_plot_resource_usage():
    model = Model()
    resources = [
        model.add_machine(name="Machine"),
        model.add_renewable(capacity=5, name="Renewable"),
        model.add_consumable(capacity=2, name="Consumable"),
    ]

    for idx in [1, 2]:
        task = model.add_task()
        model.add_mode(task, resources, duration=idx * 10, demands=[0, idx, 1])

    data = model.data()
    result = solve(data)
    sol = result.best

    plot_resource_usage(sol, data)


def test_absent_task_does_not_consume_resources():
    """An absent task must not repeat the first mode's material demand."""
    model = Model()
    material = model.add_consumable(capacity=3)
    model.add_mode(model.add_task(), material, duration=2, demands=3)
    optional = model.add_task(optional=True)
    model.add_mode(optional, material, duration=1, demands=1)

    data = model.data()
    solution = solve(data).best
    assert not solution.tasks[1].present
    assert _compute_usage(solution, data).tolist() == [[3, 3]]


@img_comp(["plot_resource_usage_resources"], **IMG_KWARGS)
def test_plot_resource_usage_resources():
    """
    Tests that resource subset is correctly plotted in the resource usage plot.
    """
    model = Model()
    resources = [
        model.add_machine(name="Machine"),
        model.add_renewable(capacity=5, name="Renewable"),
        model.add_consumable(capacity=2, name="Consumable"),
    ]

    for idx in [1, 2]:
        task = model.add_task()
        model.add_mode(task, resources, duration=idx * 10, demands=[0, idx, 1])

    data = model.data()
    result = solve(data)
    sol = result.best

    plot_resource_usage(sol, data, resources=[0])


@img_comp(["plot_resource_usage_resources_axes"], **IMG_KWARGS)
def test_plot_resource_usage_resources_axes():
    """
    Tests that resource subset is correctly plotted in the resource usage plot
    with custom axes.
    """
    model = Model()
    resources = [
        model.add_machine(name="Machine"),
        model.add_renewable(capacity=5, name="Renewable"),
        model.add_consumable(capacity=2, name="Consumable"),
    ]

    for idx in [1, 2]:
        task = model.add_task()
        model.add_mode(task, resources, duration=idx * 10, demands=[0, idx, 1])

    data = model.data()
    result = solve(data)
    sol = result.best

    _, axes = subplots(2, sharex=True)
    plot_resource_usage(sol, data, resources=[0, 2], axes=axes)


@img_comp(["plot_task_gantt"], **IMG_KWARGS)
def test_plot_task_gantt():
    data = read("data/small.mm", instance_format="psplib")
    result = solve(data)
    sol = result.best

    plot_task_gantt(sol, data)


def solve(data):
    """
    Wrapper around ``solve`` to provide deterministic results with
    OR-Tools, because parallel solves are non-deterministic.
    """
    return _solve(data, num_workers=1)
