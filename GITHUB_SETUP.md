# GitHub Setup Guide

## Creating the GitHub Repository

### Option 1: Via GitHub Website

1. Go to https://github.com/new
2. Fill in repository details:
   - **Repository name:** `species-description-generator`
   - **Description:** `Standalone Python tool for generating accurate species descriptions - supports technical and educational modes`
   - **Visibility:** Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
3. Click "Create repository"

### Option 2: Via GitHub CLI (if installed)

```bash
gh repo create species-description-generator --public --source=. --remote=origin
```

## Pushing to GitHub

After creating the repository on GitHub, you'll see instructions. Use these commands:

```bash
# Add the remote repository
git remote add origin https://github.com/YOUR_USERNAME/species-description-generator.git

# Push the code
git branch -M main
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

## Verifying the Upload

After pushing, verify everything is uploaded:

1. Visit your repository: `https://github.com/YOUR_USERNAME/species-description-generator`
2. Check that you see:
   - ✅ README.md displays properly with badges
   - ✅ All documentation files (INSTALL.md, QUICKSTART.md, etc.)
   - ✅ Source code in `src/` directory
   - ✅ Tests in `tests/` directory
   - ✅ Examples in `examples/` directory
   - ✅ LICENSE file
   - ✅ .gitignore is working (no `__pycache__`, `.pyc` files)

## Making the README Look Good

GitHub will automatically render your README.md with:
- Badges showing Python version, license, etc.
- Proper code syntax highlighting
- Formatted markdown sections

## Recommended Repository Settings

After creating the repository, consider:

1. **Add Topics** (tags for discoverability):
   - `python`
   - `species-descriptions`
   - `botanical`
   - `jepson`
   - `environmental-consulting`
   - `field-guide`
   - `data-processing`

2. **Enable Issues** (for bug reports and feature requests)

3. **Add Repository Description:**
   ```
   Standalone Python tool for generating accurate species descriptions from SpeciesListPro data. Supports technical (consulting) and educational (field-guide) modes.
   ```

4. **Set Website** (optional):
   - Link to Jepson eFlora or project documentation

## Cloning for Others

Once pushed, anyone can clone and use your tool:

```bash
git clone https://github.com/YOUR_USERNAME/species-description-generator.git
cd species-description-generator
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest  # Verify installation
```

No special permissions, API keys, or external services needed!

## Updating the Repository

When you make changes:

```bash
# See what changed
git status

# Stage changes
git add .

# Commit with message
git commit -m "Description of changes"

# Push to GitHub
git push origin main
```

## Adding Collaborators

To allow others to contribute:

1. Go to repository Settings > Collaborators
2. Click "Add people"
3. Enter their GitHub username
4. They can now push directly or create pull requests

## Release Versioning (Optional)

To create releases:

```bash
# Tag a version
git tag -a v1.0.0 -m "Initial release with dual mode support"
git push origin v1.0.0
```

Then on GitHub:
1. Go to "Releases"
2. Click "Draft a new release"
3. Select your tag
4. Add release notes
5. Publish

## Repository URL

After setup, share this URL for others to clone:
```
https://github.com/YOUR_USERNAME/species-description-generator
```

## Troubleshooting

### Authentication Required
If GitHub asks for credentials:
- Use a [Personal Access Token](https://github.com/settings/tokens) instead of password
- Or set up [SSH keys](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)

### Large Files
If you get errors about large files:
- Check .gitignore is working
- Remove any CSV files except examples
- Use `git rm --cached filename` to unstage large files

### Permission Denied
Ensure you have:
- Created the repository on GitHub first
- Used the correct repository URL
- Set up authentication (token or SSH)
