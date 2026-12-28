import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes

from pyjobshop import Consumable, ProblemData, Renewable, Solution


def plot_resource_usage(
    solution: Solution,
    data: ProblemData,
    resources: list[int] | None = None,
    axes: list[Axes] | None = None,
):
    """
    Plots the resource usage for each resource and time step.

    Parameters
    ----------
    solution
        The solution to plot.
    data
        The problem data.
    resources
        The resources (by index) to plot and in which order they should appear
        (from top to bottom). Defaults to all resources in the data instance.
    axes
        The matplotlib axes to use for plotting. It must have at least length
        ``data.num_resources`` or ``resources`` if that was provided. If not
        provided, a new set of axes will be created.
    """
    axes_count = (
        len(resources) if resources is not None else data.num_resources
    )

    if axes is None:
        _, axes = plt.subplots(axes_count, sharex=True)
        if isinstance(axes, Axes):
            axes = [axes]
        assert axes is not None  # make mypy happy

    if len(axes) < axes_count:
        msg = "The number of axes must be at least the number of resources."
        raise ValueError(msg)

    if resources is None:
        resources = list(range(data.num_resources))

    usages = _compute_usage(solution, data)

    for idx, resource in enumerate(resources):
        usage = usages[resource]
        ax = axes[idx]
        time = np.arange(len(usage))
        label = data.resources[resource].name or f"Resource {resource}"

        ax.bar(time, usage)
        ax.set_ylabel(label)
        ax.set_xlim(0, solution.makespan)

    axes[0].set_title("Resource utilization")
    axes[-1].set_xlabel("Time")


def _compute_usage(solution: Solution, data: ProblemData) -> np.ndarray:
    """
    Computes the resource usage for each resource at each time step.

    Parameters
    ----------
    solution
        The solution containing task schedules.
    data
        The problem data with resource and mode information.

    Returns
    -------
    np.ndarray
        A 2D array of shape (num_resources, makespan) with usage values.
    """
    usages = np.zeros((data.num_resources, solution.makespan))

    for task in solution.tasks:
        if not task.present:
            continue

        mode = data.modes[task.mode]

        for resource_idx, demand in zip(mode.resources, mode.demands):
            resource = data.resources[resource_idx]

            if isinstance(resource, Renewable):
                usages[resource_idx, task.start : task.end] += demand
            elif isinstance(resource, Consumable):
                usages[resource_idx, task.start :] += demand
            else:
                # Machine is a unary renewable resource.
                usages[resource_idx, task.start : task.end] += 1

    return usages
