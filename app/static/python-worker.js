// A fresh worker and virtual Python filesystem for each run. No host execution.
import { loadPyodide } from "/vendor/pyodide/pyodide.mjs";

self.onmessage = async ({data}) => {
  try {
    const python = await loadPyodide({indexURL: "/vendor/pyodide/"});
    self.postMessage({type: "ready", version: python.runPython("import sys; sys.version.split()[0]")});
    python.globals.set("_student_source", data.code);
    python.globals.set("_student_input", data.stdin);
    const started = performance.now();
    const result = python.runPython(`
import io, sys, traceback, json, builtins

class LimitedOutput(io.StringIO):
    def write(self, text):
        if self.tell() + len(text) > 65536:
            raise RuntimeError("Output limit reached (64 KB). Print fewer values.")
        return super().write(text)

_out, _err = LimitedOutput(), LimitedOutput()
def student_input(prompt=""):
    print(prompt, end="")
    line = sys.stdin.readline()
    if line == "":
        raise EOFError("Not enough input. Add one line for each input() call in Program input.") from None
    answer = line.rstrip("\\r\\n")
    print(answer)
    return answer

_old_out, _old_err, _old_input, _old_stdin = sys.stdout, sys.stderr, builtins.input, sys.stdin
sys.stdout, sys.stderr = _out, _err
sys.stdin = io.StringIO(_student_input)
builtins.input = student_input
_exit_code = 0
try:
    exec(compile(_student_source, "main.py", "exec"), {"__name__": "__main__", "__file__": "main.py"})
except SystemExit as error:
    _exit_code = error.code if isinstance(error.code, int) else (0 if error.code is None else 1)
    if error.code is not None and not isinstance(error.code, int):
        print(str(error.code), file=_err)
except BaseException:
    _exit_code = 1
    try:
        traceback.print_exc(file=_err)
    except RuntimeError:
        pass
finally:
    sys.stdout, sys.stderr, builtins.input, sys.stdin = _old_out, _old_err, _old_input, _old_stdin
json.dumps({"stdout": _out.getvalue(), "stderr": _err.getvalue(), "exit_code": _exit_code})
`);
    self.postMessage({type: "result", ...JSON.parse(result), duration_ms: Math.round(performance.now() - started)});
  } catch (error) {
    self.postMessage({type: "error", message: error.message});
  }
};
