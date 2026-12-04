# Publish this project to GitHub

The source is ready to publish, but repository creation and pushing require the account owner's GitHub access. Do not reuse the sticky-notes repository address: the reviewer requested a repository for this eCommerce project.

1. Sign in to GitHub and create a new, empty **public** repository, for example by choosing a clear name such as `makers-market`.
2. Do not add GitHub's generated README, licence, or `.gitignore`; this project already contains its source files.
3. From this project directory, run the following commands. Paste the exact HTTPS URL shown by the new GitHub repository when prompted; no placeholder address is embedded in the project.

```bash
git init
git add .
git commit -m "Complete Django eCommerce application part 1"
git branch -M main
read -p "Paste the new public GitHub repository HTTPS URL: " REPO_URL
git remote add origin "$REPO_URL"
git push -u origin main
```

4. Store the real public URL in the required text file and commit that submission detail:

```bash
printf '%s\n' "$REPO_URL" > ecommerce.txt
git add ecommerce.txt
git commit -m "Add public project repository link"
git push
```

5. Open the repository in a private/incognito browser window to confirm that it is publicly visible. Ensure the source, `Planning/`, `docs/`, `research_answers.md`, `.env.example`, and `requirements.txt` appear, while `.env`, `venv/`, database files, and media files do not.
6. Update the clone-first section in `readme.md` to use the resulting real URL if you prefer a fixed command, then commit that documentation update.

The current archive deliberately does not contain `ecommerce.txt` because no eCommerce repository URL was supplied. Running the commands above creates it with the verified value rather than an invented link.
