# Publish ORBIT to GitHub and Render

## 1. Create the new repository

On GitHub, create a **new empty repository** named `orbit-personal-ai`. Do not initialise it with a README, `.gitignore` or license because those files are already in this project.

## 2. Push the extracted project (Windows PowerShell)

Extract `orbit-personal-ai-complete.zip`. Open PowerShell inside the extracted `orbit-personal-ai` folder and run:

```powershell
git init
git branch -M main
git add .
git status --short
git commit -m "Build ORBIT personal AI platform v1.2.0"
git remote add origin https://github.com/sanjanakm31/orbit-personal-ai.git
git push -u origin main
```

Check `git status --short` before committing. Confirm that `.env`, `orbit.db`, credentials and local test data do not appear. They are excluded by `.gitignore`.

If Git asks you to authenticate, complete GitHub's browser/device sign-in flow. Do not paste a password or personal access token into this project or chat.

## 3. Create the Render deployment

1. Sign in to Render and choose **New → Blueprint**.
2. Connect the new `orbit-personal-ai` repository.
3. Review `render.yaml`: it creates one web service and one managed PostgreSQL database in Singapore.
4. Review the price and resource plan in Render, then approve only if you accept the charge.
5. Wait for the service to deploy and become Live. Visit the generated `onrender.com` URL.
6. Register your own account and test the user flows before inviting anyone else.

## 4. Enable cloud AI (optional)

In the Render web service's Environment settings, set `LLM_API_KEY` and verify `LLM_BASE_URL` and `LLM_MODEL`. Save the changes and redeploy if Render does not do so automatically. The key is server-side only; never expose it in frontend JavaScript or commit it to GitHub.

Each user must separately enable **Allow cloud AI** in their own ORBIT Settings. The app sends relevant saved context and recent conversation messages to the configured model provider only after that user opt-in.

## 5. Do not skip the beta checklist

Complete `DEPLOYMENT_CHECKLIST.md` and replace the privacy/terms templates before public use. This release is suitable as a controlled private beta after the owner has reviewed the deployment; it is not yet a fully audited commercial SaaS.
