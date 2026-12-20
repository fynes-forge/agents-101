# SQL review checklist

- Prefer explicit column lists over `SELECT *` in production queries.
- Check every `DELETE`, `UPDATE`, `DROP` and `TRUNCATE` for intent and scope. A missing `WHERE` is the usual culprit.
- Review joins for expected cardinality and duplicate amplification.
- Confirm filters, date boundaries, null handling and dialect syntax.
- Use parameterised values. Never interpolate untrusted input into SQL.

Static text checks cannot prove correctness, authorisation or safety.
