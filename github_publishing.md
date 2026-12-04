# Publish the Part 2 update to GitHub

The project's public repository is:

```text
https://github.com/Ise277/makers-market
```

The required `ecommerce.txt` file already contains this URL, and `readme.md` contains the matching clone-first setup command.

## If you are working in the existing cloned repository

Review the changes, then run:

```bash
git status
git add .
git commit -m "Complete Django eCommerce Application Part 2"
git push
```

## If you extracted this archive as a new copy

Clone the existing public repository into a separate working directory first, replace its files with this Part 2 source, and then commit/push from that clone. Alternatively, initialise the extracted folder and connect it explicitly:

```bash
git init -b main
git add .
git commit -m "Complete Django eCommerce Application Part 2"
git remote add origin https://github.com/Ise277/makers-market.git
git pull origin main --rebase
git push -u origin main
```

If Git reports unrelated histories, stop and use the clone-first approach instead of forcing a push. Never use `--force` for this coursework submission.

## Final checks

1. Open the repository in a private/incognito window and confirm that it is publicly accessible.
2. Confirm that `ecommerce.txt`, `docs/api.md`, the Postman collection, `Planning/api_plan.md`, and `Planning/api_sequence_diagram.png` are visible.
3. Confirm that `.env`, `venv/`, database files, `staticfiles/`, media uploads, and caches are absent.
4. Download the final ZIP only after the Part 2 commit has been pushed.
5. Submit the required files in the course task folder and click **Request review**.
