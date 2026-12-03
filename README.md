# Giorgiy Shepov · Professional portfolio

**Senior Software Engineer | C#/.NET, APIs, SQL & Data Platforms | Azure, Docker, AI Automation | Full-Stack Technical Lead**

[Open the interactive portfolio](https://george-shepov.github.io/Resume/) for projects, the career timeline, and resume downloads. Based in Cleveland, Ohio and open to remote engineering, contract, and consulting work.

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

GitHub Pages builds from `main` and publishes only `dist/site`. The repository uses the GitHub Pages URL with relative asset and download paths. The separate legacy VPS source-copy workflow was retired. Each new public file must be named explicitly in the site build and validation.
