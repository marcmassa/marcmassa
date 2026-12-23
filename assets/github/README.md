# Profile brand assets

Editorial Deco uses the same monogram in light and dark modes. Industrial is an alternative concept, not a second default logo. Project cards are optional; the main profile keeps native text links for accessibility. Avatar and repository social-preview images are provided for separate account/repository settings.

The compositions use Limelight, Space Grotesk, Inter and DM Mono (SIL Open Font License). The Editorial logo is a concept inspired by Artdeco MN; the Industrial SF Americana Dreams mark requires public/professional-use rights to be confirmed. Review the final marks and licensing before publication. No original Artdeco MN or SF Americana Dreams font files are copied into this repository.

## Contribution graphic

The branded contribution calendar is a **dated snapshot**, not a live counter. It uses daily aggregate activity counts and levels already published by GitHub at `https://github.com/users/marcmassa/contributions` without authentication. If the profile publicly displays anonymized private activity, those aggregates may appear in the snapshot; no private repository names, contents, tokens, or APIs are used. The live native calendar remains the source of truth.

Refresh the light and dark SVGs from the repository root with Python 3 (standard library only):

```sh
python3 scripts/update_contributions.py
```

The script checks calendar coverage and count/level agreement, then renders both SVGs. A missing or changed source fails rather than overwriting the existing graph with empty or invented data. Commit the two generated assets when you want to refresh the snapshot; no external graphic service, automatic scheduled commits, or GitHub Actions are added. To avoid a historical snapshot of anonymized activity after a profile-privacy change, refresh or remove these images accordingly.

## Editorial README navigation

The `editorial/` directory contains standalone, outlined SVG heading and link-button pairs for light and dark mode. They use the existing visual system (Limelight and Space Grotesk, both under SIL OFL) and have no external CSS, font, scripts, or network dependencies. GitHub strips custom styling from README HTML, so the profile retains native selectable body text and uses native headings with decorative rules for section navigation and accessible image labels inside links. Generate with `python scripts/render_editorial_badges.py /path/to/Limelight-Regular.ttf /path/to/SpaceGrotesk-Bold.ttf` (fontTools needed only for generation). The local preview checks do not replace rendering verification on GitHub.
