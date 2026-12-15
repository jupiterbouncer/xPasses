# Contributing to xPasses

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

Start with the [development guide](docs/development.md). For a bug, describe the fixture or match ID, team, layer, window and expected result. For a new feature, describe the question a viewer should be able to answer. Link an existing issue or include this context in the pull request.

## Make a change

1. Work on a branch from the current `master`. Keep the change focused so another contributor can reproduce the result.
2. Preserve provider credits and distinguish observations from inferred or simulated values. When changing a response, check the [API contract](docs/api.md) and the frontend types together.
3. Run these checks after setup. PowerShell, **repository root**:

   ```powershell
   ./backend/.venv/Scripts/python.exe -m pytest backend/tests -q
   npm run build
   ```

   Expect passing Python tests and generated assets in `frontend/dist`. For UI changes, open the relevant fixture at desktop and phone widths. For data changes, also check the preview function size and source links.
4. Use a short imperative subject. History uses `feat:` for features and `chore:` for deployment work. For documentation, a suitable subject is `docs: explain the simulator evaluation split`. No tracked hook enforces a prefix.

## Pull request checklist

- [ ] Explain the user-visible change and how a reviewer can reproduce it.
- [ ] State which automated and manual checks passed, including the fixture where relevant.
- [ ] Update affected docs, response examples, provider credits and model limitations.
- [ ] For UI work, check team switching, starting XI, phone layout, both themes and keyboard focus.
- [ ] For release-affecting changes, attach the [preview checks](docs/testing-and-ci.md#manual-release-check) and identify the rollback point.

[Documentation index](docs/README.md)
