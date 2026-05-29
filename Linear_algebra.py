from typing import Any

import numpy as np
from numpy import array, dot, ndarray, dtype

"""
Linear Algebra Operations

This module provides examples of basic linear algebra operations using NumPy arrays.
"""
v = array([1.,2.,3.])
# two vectors with three components
v1 = array([1., 2., 3.])
v2: ndarray[tuple[Any, ...], dtype[Any]] = array([2, 0, 1.])
# scalar multiplications/divisions
2*v1 # array([2., 4., 6.])
v1/2 # array([0.5, 1., 1.5])
# linear combinations
3*v1 # array([ 3., 6., 9.])
3*v1 + 2*v2 # array([ 7., 6., 11.])
# norm
from numpy.linalg import norm
norm(v1) # 3.7416573867739413
# scalar product
dot(v1, v2) # 5.0
v1 @ v2 # 5.0 ; alternative formulation

# elementwise operations:
v1 * v2 # array([2., 0., 3.])
v2 / v1 # array([2.,0.,.333333])
v1 - v2 # array([-1., 2., 2.])/
v1 + v2 # array([ 3., 2., 4.])