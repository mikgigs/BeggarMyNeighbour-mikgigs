"""Minimal writer of CP-SAT models (CpModelProto, protobuf text format) for OR-Tools' sat_runner.exe, plain Python.

Used where the ortools Python package is not available (no wheel for Python 3.15). Literals: variable index v,
negation -v-1. Linear constraints are lists of (var, coef) with bounds lo..hi (holes via `ne`).
"""
import os, re, subprocess

RUNNER = os.environ.get("SAT_RUNNER", "")


class Model:
    def __init__(self):
        self.vars, self.cons = [], []

    def int(self, lo, hi):
        self.vars.append((lo, hi))
        return len(self.vars) - 1

    def bool(self):
        return self.int(0, 1)

    @staticmethod
    def neg(l):
        return -l - 1

    def _enf(self, enf):
        return "".join(f" enforcement_literal: {l}" for l in enf)

    def linear(self, terms, lo, hi, enf=(), holes=()):
        """lo <= sum(coef * var) <= hi, except the values in holes, when all enf literals are true."""
        terms = [(v, c) for v, c in terms if c != 0]
        dom, a = [], lo
        for x in sorted(holes):
            if lo <= x <= hi:
                if a <= x - 1:
                    dom += [a, x - 1]
                a = x + 1
        if a <= hi:
            dom += [a, hi]
        if not dom:
            dom = [1, 0]
        vs = ", ".join(str(v) for v, _ in terms)
        cs = ", ".join(str(c) for _, c in terms)
        self.cons.append(f"constraints {{{self._enf(enf)} linear {{ vars: [{vs}] coeffs: [{cs}] domain: [{', '.join(map(str, dom))}] }} }}")

    def eq(self, terms, k, enf=()):
        self.linear(terms, k, k, enf)

    def ne(self, terms, k, enf=(), lo=-10**9, hi=10**9):
        self.linear(terms, lo, hi, enf, holes=(k,))

    def bool_or(self, lits, enf=()):
        self.cons.append(f"constraints {{{self._enf(enf)} bool_or {{ literals: [{', '.join(map(str, lits))}] }} }}")

    def bool_and(self, lits, enf=()):
        self.cons.append(f"constraints {{{self._enf(enf)} bool_and {{ literals: [{', '.join(map(str, lits))}] }} }}")

    def element(self, index, arr, target):
        ex = " ".join(f"exprs {{ vars: {v} coeffs: 1 }}" for v in arr)
        self.cons.append(f"constraints {{ element {{ linear_index {{ vars: {index} coeffs: 1 }} "
                         f"linear_target {{ vars: {target} coeffs: 1 }} {ex} }} }}")

    def table(self, vs, rows):
        """The tuple of variables vs is one of the rows (allowed assignments)."""
        ex = " ".join(f"exprs {{ vars: {v} coeffs: 1 }}" for v in vs)
        vals = ", ".join(str(x) for row in rows for x in row)
        self.cons.append(f"constraints {{ table {{ {ex} values: [{vals}] }} }}")

    def reify_eq(self, var, k):
        """A literal that is true iff var == k."""
        l = self.bool()
        self.eq([(var, 1)], k, enf=[l])
        lo, hi = self.vars[var]
        self.ne([(var, 1)], k, enf=[self.neg(l)], lo=lo, hi=hi)
        return l

    def text(self):
        v = "\n".join(f"variables {{ domain: [{lo}, {hi}] }}" for lo, hi in self.vars)
        return v + "\n" + "\n".join(self.cons) + "\n"

    def solve(self, path, seconds, workers, log=False, extra=""):
        """Write the model, run sat_runner, return (status, values or None)."""
        with open(path, "w") as f:
            f.write(self.text())
        out = path + ".resp.txt"
        if os.path.exists(out):
            os.remove(out)
        params = f"num_workers:{workers}" + (f",max_time_in_seconds:{seconds}" if seconds > 0 else "")             + (",log_search_progress:true" if log else "") + ("," + extra if extra else "")
        cmd = [RUNNER, f"--input={path}", f"--output={out}", f"--params={params}"]
        if log:                                        # solver log streamed to PATH.log while it runs
            with open(path + ".log", "w") as lf:
                p = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, text=True)
            p.stdout = p.stderr = ""
        else:
            p = subprocess.run(cmd, capture_output=True, text=True)
        txt = open(out).read() if os.path.exists(out) else ""
        m = re.search(r"status:\s*(\w+)", txt)
        status = m.group(1) if m else "NO_RESPONSE: " + (p.stderr[-500:] + p.stdout[-500:])
        sol = [int(x) for x in re.findall(r"^solution:\s*(-?\d+)", txt, re.M)]
        if not sol:
            mm = re.search(r"solution:\s*\[([^\]]*)\]", txt)
            if mm:
                sol = [int(x) for x in mm.group(1).replace(",", " ").split()]
        return status, (sol if sol else None)

    def solve_chunked(self, path, chunk, workers, total=0, extra=""):
        """Resumable solve: chunks of `chunk` seconds; each chunk saves its response (with the tightened variable
        domains) as PATH.chunkK.resp.txt and the next chunk starts from it (--domain_file). Restarting the same
        call after any stop continues from the last saved chunk. total = 0: no overall limit.
        Returns (status, values or None)."""
        if not os.path.exists(path):
            with open(path, "w") as f:
                f.write(self.text())
        k = 0
        while os.path.exists(f"{path}.chunk{k + 1}.resp.txt"):
            k += 1
        spent = 0
        while True:
            prev = f"{path}.chunk{k}.resp.txt" if k else ""
            if prev:
                txt = open(prev).read()
                m = re.search(r"status:\s*(\w+)", txt)
                st = m.group(1) if m else "UNKNOWN"
                if st in ("OPTIMAL", "FEASIBLE", "INFEASIBLE"):
                    sol = [int(x) for x in re.findall(r"^solution:\s*(-?\d+)", txt, re.M)]
                    if not sol:
                        mm = re.search(r"solution:\s*\[([^\]]*)\]", txt)
                        sol = [int(x) for x in mm.group(1).replace(",", " ").split()] if mm else []
                    return st, (sol or None)
            if total and spent >= total:
                return "UNKNOWN", None
            out = f"{path}.chunk{k + 1}.resp.txt"
            part = f"{path}.chunk{k + 1}.part.resp.txt"      # .txt ending: the response is written as text
            params = (f"num_workers:{workers},max_time_in_seconds:{chunk},log_search_progress:true,"
                      f"fill_tightened_domains_in_response:true") + ("," + extra if extra else "")
            cmd = [RUNNER, f"--input={path}", f"--output={part}", f"--params={params}"]
            if prev:
                cmd.append(f"--domain_file={prev}")
            with open(path + ".log", "a") as lf:
                lf.write(f"\n=== chunk {k + 1} (domains from {prev or 'none'}) ===\n"); lf.flush()
                subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, text=True)
            if not os.path.exists(part):
                return "NO_RESPONSE", None
            os.replace(part, out)                 # a chunk counts only when its response is complete
            k += 1; spent += chunk
