# Giorgiy Shepov · Professional portfolio

**Senior Software Engineer | C#/.NET, APIs, SQL & Data Platforms | Azure, Docker, AI Automation | Full-Stack Technical Lead**

[Open the canonical résumé](https://giorgiy.org/) for the full career timeline, education, publications, diploma images, and résumé downloads. The portfolio lives at [portfolio.giorgiy.org](https://portfolio.giorgiy.org/). Based in Cleveland, Ohio and open to remote engineering, contract, and consulting work.

## Resume downloads

| Resume | PDF | Editable Word |
| --- | --- | --- |
| Canonical ATS | [PDF](resumes/giorgiy-shepov-canonical-ats.pdf) | [DOCX](resumes/giorgiy-shepov-canonical-ats.docx) |
| AI Developer / Applied AI Engineer | [PDF](resumes/giorgiy-shepov-applied-ai-engineer.pdf) | [DOCX](resumes/giorgiy-shepov-applied-ai-engineer.docx) |
| Senior .NET / Full Stack Engineer | [PDF](resumes/giorgiy-shepov-senior-dotnet-full-stack.pdf) | [DOCX](resumes/giorgiy-shepov-senior-dotnet-full-stack.docx) |
| Technical Lead / Solutions Architect | [PDF](resumes/giorgiy-shepov-technical-lead-solutions-architect.pdf) | [DOCX](resumes/giorgiy-shepov-technical-lead-solutions-architect.docx) |

## Profile and maintenance

[Profile source](PROFILE_SOURCE_OF_TRUTH.md) · [Career history](FULL_CAREER_HISTORY.md) · [LinkedIn](LINKEDIN_PROFILE.md) · [Job-board copy](JOB_BOARD_PROFILES.md) · [Alignment checklist](PROFILE_ALIGNMENT_CHECKLIST.md)

Edit the profile JSON first. Regenerate the resumes with Python and LibreOffice, then rebuild the site and generated profile text. Poppler is used for PDF checks.

```sh
python3 -m pip install -r requirements-resume.txt
python3 scripts/generate_resumes.py
python3 scripts/build_site.py
python3 scripts/validate_release.py
python3 -m http.server 8000 --directory dist/site
```

GitHub Actions validates pull requests. The canonical deployment is the manual VPS workflow, which creates an immutable release under `/srv/www/giorgiy.org/releases/`, atomically switches the `current` symlink, and verifies the uploaded release manifest. The shared-edge deployment verifies the public page, TLS, routing, and served commit at `https://giorgiy.org/`. The VPS workflow uses the `GIORGIY_VPS_HOST`, `GIORGIY_VPS_USER`, `GIORGIY_VPS_PORT`, `GIORGIY_VPS_SSH_KEY`, and `GIORGIY_VPS_KNOWN_HOSTS` repository secrets. Dispatch it with a prior immutable SHA to roll back. Each new public file must be named explicitly in the site build and validation.
