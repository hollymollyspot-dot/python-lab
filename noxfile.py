import nox
nox.options.sessions=['build']
@nox.session(python='3.12',reuse_venv=True)
def build(session):
    session.install('-r','requirements.txt')
    session.run('python','scripts/build_site.py')
    session.run('python','scripts/audit_site.py',external=False)
@nox.session(python='3.12',reuse_venv=True)
def benchmark(session):
    session.install('-r','requirements.txt')
    session.run('python','scripts/benchmark.py')
