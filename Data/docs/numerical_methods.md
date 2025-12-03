# Numerical Methods – Study Notes

## Simpson’s Rule
Simpson’s Rule is used to approximate definite integrals by fitting parabolas to small sub-intervals of the curve.

Key points:
- Works best when the function is smooth.
- Uses weighted averages of function values.
- More accurate than basic trapezoidal rule for the same number of points.

Example idea:
To approximate an integral, split the interval into an even number of segments, evaluate the function, and apply Simpson’s coefficients (1, 4, 2, …, 4, 1).

---

## Cubic Splines
A cubic spline is a piecewise function made of cubic polynomials.

Properties:
- Smooth overall curve.
- First and second derivatives match at interior knots.
- Useful for interpolation when data is uneven.

---

## Newton’s Method
Newton’s method is used to approximate roots of equations.

Algorithm:
- Start with an initial guess.
- Iteratively refine the guess using the derivative.

Strength:
- Fast convergence when close to the true root.
