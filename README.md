# Athul Raj K. author website
1. Edit CONFIG and CONTENT at the top of build.py (SITE URL, EMAIL, FORM_ENDPOINT, NEWS_ENDPOINT, SOCIAL, books, posts).
2. Put images in assets/: author.jpg, hi-cover.jpg, hi2-cover.jpg, og-image.jpg (1200x630). Missing images show tasteful placeholders.
3. Run `python3 build.py`, then publish the dist/ folder (GitHub Pages, Netlify, Cloudflare Pages). Project pages: set BASE="/repo-name".
4. Forms: create a free Formspree/Basin form and paste its URL in FORM_ENDPOINT. Newsletter: paste Buttondown/MailerLite endpoint in NEWS_ENDPOINT. Without these, contact falls back to mailto once EMAIL is set.
5. Reader feedback is delivered to you privately; nothing is published until you add it yourself.
6. After launch, submit sitemap.xml in Google Search Console and Bing Webmaster Tools. Add new posts to POSTS and rebuild.
SEO for search + AI: static HTML, JSON-LD (Person, WebSite, Book, Article), canonical, Open Graph, sitemap, robots.txt allowing major AI crawlers, and llms.txt.
