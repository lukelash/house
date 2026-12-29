# house

Examining house prices in the Chicago area.

Site: https://lukelash.github.io/house/

A Next.js app with shadcn/ui controls (`components/ui`), exported as static files and deployed to GitHub Pages by `.github/workflows/deploy.yml` on each push to `main`.

Local development: `npm install`, then `npm run dev` and open http://localhost:3000/house/.

## Pages

- `/` (`app/page.tsx`): properties matching the search parameters (empty until they are set).
- `/trends/` (`app/trends/`): home value trends for the city of Chicago.

To refresh the data: `python -I scripts/build_data.py <folder outside the repo>` (use an empty folder to get new files).
