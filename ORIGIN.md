# About this copy

This repository is a copy of [Open Generative AI](https://github.com/Anil-matcha/Open-Generative-AI)
by Anil Chandra Naidu Matcha and the Open Generative AI contributors, released under the MIT licence
(see `LICENSE`). All credit for the code goes to the original authors.

The original project pulls three of its packages in as git submodules. In this copy their files are
included directly, so the repository builds on its own without `git submodule` steps:

| Folder | Original repository | Commit copied |
|---|---|---|
| `packages/Vibe-Workflow` | https://github.com/SamurAIGPT/Vibe-Workflow | c65ce897e82bf73659c2725528c8492cd609d831 |
| `packages/Open-Poe-AI` | https://github.com/Anil-matcha/Open-Poe-AI | 3e21ebc92d93bd699ffc6000bbcf980eaa8830cb |
| `packages/Open-AI-Design-Agent` | https://github.com/Anil-matcha/Open-AI-Design-Agent | ebc0ce7650baad0d13797ccd471c883e78be3161 |

Each of those packages is MIT licensed too (see their own `LICENSE` or README).

## Build and run (web version)

```bash
npm install
npm run build:packages
npm run build
npm start          # serves http://localhost:3000
```

Generation runs through the Muapi.ai API and needs your own Muapi key, entered in the app.
No API key is stored in this repository.
