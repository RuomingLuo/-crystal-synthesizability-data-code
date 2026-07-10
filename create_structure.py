import os

import numpy as np
from ase import Atoms
from ase.io import write
from tqdm import tqdm


def periodic_distance(point, points, cell):
    """
    Compute the minimum-image distances from one point to a set of points.
    """
    delta = points - point
    delta -= np.round(
        np.linalg.solve(cell.T, delta.T).T
    ) @ cell
    return np.linalg.norm(delta, axis=1)


def is_valid_position(
    new_point,
    existing_points,
    cell,
    min_distance,
):
    """
    Check whether a new atomic position satisfies the minimum-distance criterion.
    """
    if len(existing_points) == 0:
        return True

    distances = periodic_distance(
        new_point,
        np.array(existing_points),
        cell,
    )

    return np.all(distances >= min_distance)


def generate_structure(
    atom_counts,
    cell,
    min_distance,
):
    """
    Generate a random atomic structure.

    Parameters
    ----------
    atom_counts : dict
        Dictionary containing element symbols and their numbers.
    cell : ndarray
        3 × 3 lattice matrix.
    min_distance : float
        Minimum allowed interatomic distance.

    Returns
    -------
    ase.Atoms
        Generated atomic structure.
    """
    symbols = []
    positions = []

    for element, count in atom_counts.items():
        for _ in range(count):
            while True:
                new_point = np.dot(
                    np.random.rand(3),
                    cell,
                )

                if is_valid_position(
                    new_point,
                    positions,
                    cell,
                    min_distance,
                ):
                    positions.append(new_point)
                    symbols.append(element)
                    break

    atoms = Atoms(
        symbols=symbols,
        positions=positions,
        cell=cell,
        pbc=True,
    )

    return atoms


def save_structure_as_poscar(
    atoms,
    filename,
):
    """
    Save a structure in VASP POSCAR format.
    """
    write(filename, atoms, format="vasp")


def main(index):
    cell = np.array(
        [
            [5.053988934, 0.0000000000, 0.0000000000],
            [2.526994467, 4.376882807, 0.0000000000],
            [2.526994467, 1.458960936, 4.126564684],
        ]
    )

    atom_counts = {"C": 32}
    min_distance = 1.0

    output_dir = f"generated_structures{index}"
    os.makedirs(output_dir, exist_ok=True)

    for i in range(100):
        atoms = generate_structure(
            atom_counts,
            cell,
            min_distance,
        )

        poscar_filename = os.path.join(
            output_dir,
            f"POSCAR_{i + 1}",
        )

        save_structure_as_poscar(
            atoms,
            poscar_filename,
        )


if __name__ == "__main__":
    for i in tqdm(range(1)):
        main(i)