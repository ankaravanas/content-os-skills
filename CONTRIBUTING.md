# Contributing

The most useful thing you can send is a real case: what you asked, what came back, and what you expected.

## Change a skill

1. Fork the repo and make a branch.
2. Edit `skills/<name>/SKILL.md`, or its `references/examples.md`.
3. Try it on 2 real requests, before and after the change.
4. Run the check:

   ```
   pip install pyyaml
   python3 scripts/validate.py
   ```

5. Open a pull request with both results.

## Add a skill

- The folder name and `name` match: lowercase letters, numbers and hyphens.
- `description` says what it does and when to use it, up to 1024 characters.
- `SKILL.md` stays under 200 lines. Long examples go in `references/examples.md`.
- It works alone. It may mention another skill, and it must not need one.
- It ends with "Check before you deliver".
- Add it to the table in the README and to the changelog.

## Style

- Say what to do. Give the reason when it is not obvious.
- One specific example is worth more than 3 rules.
- No long dashes, no private data, no client names.
- Text you did not write needs a license that allows it.

## Release

1. Update the version in `.claude-plugin/plugin.json` and in every `SKILL.md`.
2. Add the changes to `CHANGELOG.md`.
3. Push a tag such as `v1.1.0`. GitHub builds the ZIPs and the release.
