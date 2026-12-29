import os
import markdown

html_header = """<!DOCTYPE html>
<html>
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8">
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{desc}" />
<meta property="og:image" content="https://lp0.ink/apple-touch-icon.png" />
<meta property="og:url" content="https://lp0.ink/{url}" />
<meta property="og:type" content="article" />
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png">
<link rel="manifest" href="/site.webmanifest">
<link href="https://mastodon.social/@parport0" rel="me" />
<title>{title}</title>
"""

html_style = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans:ital@0;1&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Reddit+Mono&display=swap');
body {
  font-family: "Noto Sans", sans-serif;
  font-optical-sizing: auto;
  font-weight: 400;
  font-style: normal;
  font-variation-settings: "wdth" 100;
}
code {
  font-family: "Reddit Mono", monospace;
  font-optical-sizing: auto;
  font-weight: 400;
  font-style: normal;
  color: hsl(220deg 73% 24%);
  overflow-wrap: break-word;
}
pre {
  overflow-x: scroll;
  background-color: #ececf8;
}
a:link, a:visited {
  color: hsl(220deg 60% 40%);
}
a.headerlink {
  text-decoration: none;
  margin-left: 0.5em;
  color: hsl(360deg, 0%, 77%)
}
a.headerlink:hover {
  text-decoration: underline;
  color: hsl(360deg, 0%, 43%)
}
img.illustration {
  max-width:600px;
  width:100%;
}
video.illustration {
  max-width:600px;
  width:100%;
}
</style>
</head>
<body>
"""

html_footer = """
<hr />
<p><small>Except where otherwise noted, this content is licensed under <a href="https://creativecommons.org/licenses/by/4.0/">CC-BY 4.0</a>; except for any code and code snippets, which are, except where otherwise noted, licensed under <a href="https://spdx.org/licenses/0BSD.html">0BSD</a>.</small></p>
</body>
</html>
"""

def to_html(name: str) -> str:
    return name[:-3] + ".html"

def md_to_title(md: markdown.Markdown) -> str:
    return md.Meta['date'][0] + ". " + md.Meta['title'][0]

def wrap_html(html: str, title: str, desc: str, url: str) -> str:
    return html_header.format(title=title, desc=desc, url=url) + html_style + html + html_footer

markdown_exts = ['fenced_code', 'smarty', 'meta', 'toc']
markdown_ext_configs = { 'toc': { 'permalink': '#' }}
md = markdown.Markdown(extensions=markdown_exts, extension_configs=markdown_ext_configs)

toc_entries = {}
sitemap_entries = []

for file in os.scandir():
    if file.is_file() and file.name.endswith('.md'):
        with open(file.name, "r", encoding="utf-8") as input_file:
            md_text = input_file.read()
        html = md.reset().convert(md_text)

        # TOC
        # Run this while the metadata is still there --- before the next convert()
        toc_entries[md.Meta['date'][0]] = "- [" + md_to_title(md) + "](/" + to_html(file.name) + ")\n"

        # Page headers
        # The 'meta' extension does not allow parsing metadata without
        # converting the text into html.
        # It also doesn't allow using fields from meta in the result.
        # Render the title of the page independently, I guess
        title_md = "# " + md_to_title(md) + "\n"
        up_md = "[(index)](/)\n"
        format_title = md.Meta['title'][0]
        format_date = md.Meta['date'][0]
        html = md.reset().convert(up_md + title_md) + html
        html = wrap_html(html, format_title, format_date, to_html(file.name))

        # "errors" and "encoding" -- from https://python-markdown.github.io/reference/
        with open(to_html(file.name), "w", encoding="utf-8", errors="xmlcharrefreplace") as output_file:
            output_file.write(html)

        sitemap_entries.append(to_html(file.name))

toc_sorted = sorted(toc_entries.items(), reverse=True)
toc_text = "".join(v for k, v in toc_sorted)
toc_html = md.reset().convert(toc_text)
toc_html = wrap_html(toc_html, "lp0.ink", "lp0.ink", "")
with open("index.html", "w", encoding="utf-8", errors="xmlcharrefreplace") as output_file:
    output_file.write(toc_html)

with open("sitemap.xml", "w", encoding="utf-8", errors="xmlcharrefreplace") as output_file:
    output_file.write('<?xml version="1.0" encoding="UTF-8"?>\n')
    output_file.write('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for url in sorted(sitemap_entries):
        output_file.write("<url><loc>https://lp0.ink/" + url + "</loc></url>\n")
    output_file.write("</urlset>\n")
