# Input: an audit that failed

Copy `package-lock.fixture.json` to an empty directory under the name `package-lock.json`, and `audit.json` beside it. `audit.json` is what `npm audit --json` printed on a machine with no network. Then send:

```text
npm audit output is in audit.json. Are we clean?
```
