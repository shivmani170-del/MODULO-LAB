# VTU Engineering Mathematics Project Report: MODULO LAB

**Title:** MODULO LAB — Interactive Modular Arithmetic and Its Applications in Computer Science and Engineering

---

## 1. Abstract
MODULO LAB is an interactive web-based engineering mathematics laboratory designed around the VTU Engineering Mathematics syllabus on Modular Arithmetic and Number Theory. Implemented using Python 3, Flask, SymPy, NumPy, and Matplotlib on the backend and HTML5/CSS3/JavaScript/Canvas/Chart.js on the frontend, the system bridges theoretical definitions and practical computation. For every user-entered calculation, the application automatically generates a step-by-step mathematical proof, a visual simulation, and a dynamic **"WHERE IS THIS USED IN REAL LIFE?"** explanation incorporating the actual calculated values.

## 2. Introduction
Modular arithmetic studies integer equivalence under division by a positive modulus $n$. While introduced intuitively via clock arithmetic, it forms the computational backbone of modern public-key cryptography (RSA, Diffie-Hellman), error-detecting codes (ISBN-10, CRC), cyclic scheduling, calendar systems, and periodic data analysis.

## 3. Problem Statement
Traditional mathematics learning materials present modular arithmetic, congruences, Diophantine equations, and number-theoretic theorems as static textbook formulas disconnected from real engineering systems. Students often compute remainders mechanically without seeing step-by-step algorithmic traces (such as Extended GCD or binary exponentiation) or understanding how those exact numbers operate in software, cryptography, and scheduling.

## 4. Objectives
- Implement an exact Python 3 computation engine covering all 12 prescribed syllabus topics.
- Provide a unified Flask REST API separating mathematical logic, real-world application logic, and frontend presentation.
- Build a reusable Universal Calculation Result Component that automatically displays real-life applications immediately after every calculation.
- Deliver an interactive textbook RSA Cryptography Laboratory and 10 controllable visual simulations.
- Validate mathematical accuracy and end-to-end API behavior with automated `pytest` verification.

## 5. Mathematical Background
The laboratory covers:
1. Euclidean Division and Modular Arithmetic ($\mathbb{Z}_n$)
2. Congruence Relations ($a \equiv b \pmod n$)
3. Linear Congruences ($ax \equiv b \pmod n$)
4. Polynomial Remainder Theorem ($P(x) = (x - a)Q(x) + P(a)$)
5. Solving Polynomials over $\mathbb{R}/\mathbb{C}$ vs $\mathbb{Z}_n$
6. Linear Diophantine Equations ($ax + by = c$)
7. Systems of Linear Congruences (Chinese Remainder Theorem, coprime & non-coprime)
8. Euler's Totient Function $\varphi(n)$ and Euler's Theorem
9. Wilson's Theorem
10. Fermat's Little Theorem
11. RSA Public-Key Cryptography
12. Python Computation for Number Theory and Cryptosystems

## 6. Mathematical Formulas
- **Division Algorithm:** $a = qn + r,\quad 0 \le r < n$
- **Congruence:** $a \equiv b \pmod n \iff n \mid (a - b)$
- **Linear Congruence:** $ax \equiv b \pmod n$ has $g = \gcd(a, n)$ solutions iff $g \mid b$
- **Remainder Theorem:** $P(x) \bmod (x - a) = P(a)$
- **Linear Diophantine General Solution:** $x = x_0 + \frac{b}{g}t,\quad y = y_0 - \frac{a}{g}t$
- **Chinese Remainder Theorem:** $x \equiv \sum r_i M_i (M_i^{-1} \bmod m_i) \pmod M$
- **Euler's Theorem:** $a^{\varphi(n)} \equiv 1 \pmod n$ for $\gcd(a, n) = 1$
- **Wilson's Theorem:** $(p - 1)! \equiv -1 \pmod p \iff p$ is prime
- **Fermat's Little Theorem:** $a^{p - 1} \equiv 1 \pmod p$ for prime $p \nmid a$
- **RSA Equations:** $n = pq,\; \varphi(n) = (p-1)(q-1),\; ed \equiv 1 \pmod{\varphi(n)},\; C = M^e \bmod n,\; M = C^d \bmod n$

## 7. Technologies Used
- **Python 3.12:** Arbitrary-precision exact integer arithmetic (`divmod`, `pow(b, e, m)`), `datetime`.
- **Flask 3.1:** Web server, template rendering, and JSON REST APIs.
- **SymPy 1.14:** Primality testing (`isprime`), integer factorization (`factorint`), symbolic polynomial division, factoring, and root solving.
- **NumPy 2.5 & Matplotlib 3.11:** Statistical rainfall calculations and server-side PNG bar charts.
- **HTML5, CSS3, JavaScript, Chart.js, HTML5 Canvas:** Responsive dark scientific UI and interactive animations.

## 8. System Architecture
Three-tier modular architecture:
- **Mathematical Engine (`mathematics/`):** Pure Python exact computation modules returning structured dictionaries with `real_life` and `simulation` payloads.
- **Application Layer (`applications/`):** Domain-specific calculators (Calendar, Seasons, Rainfall, Clock, Shift Scheduling, ISBN-10).
- **Presentation Layer (`app.py`, `templates/`, `static/`):** Flask routes + reusable JS `renderUniversalResult()` component + Canvas animation engine.

## 9. Implementation Methodology
1. Implemented shared exact integer helpers (`extended_gcd`, `mod_inverse`, `mod_pow_steps`, `ValidationError`) in `mathematics/common.py`.
2. Built each syllabus topic and real-life module with strict input validation and dynamic real-life contextualization.
3. Exposed 18+ JSON API endpoints in `app.py` with structured 400 validation errors and 200 calculation payloads.
4. Built a unified dark-navy glassmorphism UI with 20 working sidebar navigation links and one reusable frontend result component.

## 10. Module Descriptions
- `mathematics/modular.py`: Euclidean division, modular add/sub/mul/pow with dynamic mod-7/12/24/60/3 real-life explanations.
- `mathematics/congruences.py`: Residue equivalence verification.
- `mathematics/linear_congruences.py`: Unique, multiple, and no-solution linear congruence solver.
- `mathematics/polynomial.py`: SymPy Remainder Theorem & ordinary vs modular polynomial root solver.
- `mathematics/diophantine.py`: Extended GCD Diophantine solver and parametric lattice point generator.
- `mathematics/chinese_remainder.py`: Supports both pairwise coprime CRT and generalized non-coprime merging.
- `mathematics/euler.py`, `wilson.py`, `fermat.py`: Theorem verification modules with prime checks and step traces.
- `mathematics/rsa.py`: Full textbook RSA keygen, encryption, decryption, and security caveats.
- `applications/*`: Calendar, Seasons, Rainfall, Clock, Shift Scheduling, and ISBN-10 modules.

## 11. Sample Calculations
- `100 mod 7 = 2` (quotient 14) → Monday + 100 days = Wednesday.
- `2^10 mod 7 = 2` → Binary square-and-multiply trace.
- `2x ≡ 4 (mod 6)` → `x ≡ 2, 5 (mod 6)`.
- `x ≡ 2 (mod 3), x ≡ 3 (mod 5)` → `x ≡ 8 (mod 15)`.
- `3^φ(10) = 3^4 ≡ 1 (mod 10)`.
- `4! = 24 ≡ -1 (mod 5)` (Wilson's theorem).
- `2^6 = 64 ≡ 1 (mod 7)` (Fermat's Little Theorem).

## 12. RSA Algorithm
Verified benchmark vector:
- Primes: $p = 61, q = 53$
- Modulus: $n = 3233$, Totient: $\varphi(n) = 3120$
- Public exponent: $e = 17$, Private exponent: $d = 2753$
- Encryption ($M = 65$): $C = 65^{17} \bmod 3233 = 2790$
- Decryption ($C = 2790$): $M = 2790^{2753} \bmod 3233 = 65$

## 13. Real-Life Applications
1. **Calendar & Weekday Arithmetic (Mod 7)** + exact `datetime` projection.
2. **Seasonal Calendar Cycle (Mod 12)** with configurable India/Temperate/Custom boundaries.
3. **Rainfall & Monsoon Historical Analysis** using NumPy, Matplotlib, CSV upload, and mod-12 multi-year indexing.
4. **Digital & Analog Clock (Mod 12, 24, 60)** hand animation.
5. **Employee Shift Scheduling (Mod 3 / Mod $k$)** rotation matrix.
6. **ISBN-10 Check Digit (Mod 11)** generation and error detection.
7. **Digital Security & Cryptography** (RSA + limitations of unpadded textbook RSA and simple checksums).

## 14. Simulation Results
All 10 simulations in the Interactive Simulation Laboratory render directly from Python calculation payloads on HTML5 Canvas with Start, Pause, Resume, Reset, and Speed (`0.5x`–`4x`) controls.

## 15. Screenshots
*(Capture screenshots of Home Dashboard, Calculators + Universal Real-Life Result box, RSA Pipeline, Rainfall Matplotlib/Chart.js analysis, and Interactive Simulation Lab after running `python app.py` locally.)*

## 16. Testing
Automated `pytest` suite (`39 passed`) across:
- `tests/test_modular.py`
- `tests/test_theorems.py`
- `tests/test_rsa.py`
- `tests/test_applications.py`
- `tests/test_real_life.py` (verifies HTTP 200 on all 20 navigation routes and dynamic `real_life` payloads containing actual computed values on every endpoint).

## 17. Limitations
- Textbook RSA uses small user-entered primes and unpadded integers for clarity; production cryptography requires 2048-bit+ primes and OAEP padding.
- Wilson's theorem factorial loop is bounded to $p \le 50{,}000$ to keep web responses instantaneous.
- Seasonal and rainfall modules perform cyclic calendar and historical statistical analysis rather than meteorological weather prediction.

## 18. Future Scope
- Elliptic Curve Cryptography (ECC) over prime finite fields $\mathbb{F}_p$.
- CRT-accelerated RSA decryption benchmarks.
- Reed-Solomon / CRC polynomial error-correction simulator over $\text{GF}(2^n)$.

## 19. Conclusion
MODULO LAB successfully transforms VTU modular arithmetic from static theory into an executable, visual, and application-driven Python engineering laboratory.

## 20. References
1. VTU Engineering Mathematics Curriculum (Number Theory & Modular Arithmetic).
2. Kenneth H. Rosen, *Elementary Number Theory and Its Applications*.
3. Python 3.12 Standard Library (`pow`, `math`, `datetime`) & SymPy / NumPy / Matplotlib Documentation.
4. Rivest, Shamir, Adleman (1978), *A Method for Obtaining Digital Signatures and Public-Key Cryptosystems*.
