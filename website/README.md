# os.kingar1000.xyz

The AR OS website: plain HTML, CSS and one script. No build step, cookies or trackers.
Everything that is served is in `public/`.

## Put it online with Cloudflare Pages

1. In the Cloudflare dashboard, create a Pages project and connect this repository.
2. Framework preset: **None**. Build command: leave empty. Root directory: `website`. Output directory: `public`.
3. After the first deployment, open **Custom domains** and add `os.kingar1000.xyz`.

## Or with Cloudflare Workers

`wrangler.jsonc` holds the settings, including the domain. From this folder:

```sh
npx wrangler login
npx wrangler deploy
```

## The download button

The page asks GitHub for the latest release. Once a release with an `.iso` file is public,
the button links straight to it and shows its size. Until then it says that the first
version is being tested. This needs the repository to be public.

## Updates for AR OS

`public/apt` is the update server of AR OS, so installed systems need this website to stay
online. To send an update, start **Publish update** in the Actions tab on GitHub. It builds the
packages, signs them with the secret `AR_APT_KEY` and commits them here; Cloudflare Pages then
puts them online. Keep a safe copy of that key: without it, installed systems accept no updates.

## Preview on your computer

```sh
python3 -m http.server -d public
```

The typeface is Inter, under the SIL Open Font License (`public/fonts/LICENSE.txt`).
