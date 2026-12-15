# Marketplace testing

```sh
make test-setup  # isolated Python 3.12, pinned requirements-test.txt
make test       # all model-fit self-test controls plus installer integration scenarios
```

The unittest controls use synthetic data and local loopback HTTP, with real Policy/audit
wrappers where applicable. The installer uses a fake Claude executable in a temporary
folder; it does not install plugins into the operator's client. Neither test stage calls
a real model or VMware backend. Real model comparison and client/UAT acceptance remain
separate, explicitly configured activities. A successful self-test is not a model score.

Preparation and execution are separate; `make test` never installs dependencies. Save the
complete log and final exit status (both commands must pass), source HEAD/diff and the
actual interpreter/package inventory. Missing dependencies are setup failures, not PASS.
Update requirements-test.in and regenerate the universal lock for the supported Python 3.10+ matrix:
`uv pip compile --universal --python-version 3.10 requirements-test.in -o requirements-test.txt`.
[中文说明](TESTING-CN.md).
