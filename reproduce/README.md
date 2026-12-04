# reproduce/ (planned)

What the program's independent evaluators need to reproduce a scheme from this code. Each model is frozen in
[`../spec/`](../spec/) before its held-out data are opened. Reproduction then takes one of three routes:

1. **Controlled-access cohorts.** The evaluator obtains the same data release and runs the code on held-out
   participants listed here in advance.
2. **Hospital records.** The same pipeline is run inside the site; only summary results leave.
3. **Synthetic data.** A synthetic dataset with the same structure, for running the pipeline end to end.

**Goes to:** independent evaluators. **Due:** a scheme reproduced by Year 2.

Status: placeholder.
