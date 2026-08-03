# Test Results

## Static source and asset test

Command:

```bash
python smoke_test.py
```

Expected result after successful project generation:

```text
GARGANTUA STATIC SMOKE TEST: PASSED
Checked 16 required files and 14 source invariants.
Run browser GPU validation at: http://localhost:8080/?selftest=1
```

## Runtime WebGL test

URL:

```text
http://localhost:8080/?selftest=1
```

Runtime report is exposed as:

```javascript
window.__GARGANTUA_TEST_RESULTS__
```

The report checks:

- WebGL context creation
- Non-zero drawing buffer
- Camera finite-number state
- Shader program compilation
- Initial composer render
- `gl.getError() === gl.NO_ERROR`

## Validation status

The source includes automated static and browser-side diagnostics. Actual GPU
results must be collected on the target browser/device because WebGL shader
compilation, floating-point precision and driver behavior cannot be executed
inside the project-generation environment.
