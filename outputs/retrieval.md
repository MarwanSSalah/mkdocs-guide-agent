# Sample questions and retrieved context

Top 4 chunks from Chroma (cosine similarity, higher is better) for each question, as asked.

## How do I add a page to the navigation?

*Needs: Docs only*

~~~~text
[1] Writing your docs > File layout > Configure Pages and Navigation
source: user-guide/writing-your-docs.md | https://www.mkdocs.org/user-guide/writing-your-docs/#configure-pages-and-navigation | score 0.745

Writing your docs > File layout > Configure Pages and Navigation

The nav configuration setting in your `mkdocs.yml` file
defines which pages are included in the global site navigation menu as well as
the structure of that menu. If not provided, the navigation will be
automatically created by discovering all the Markdown files in the
documentation directory. An automatically created
navigation configuration will always be sorted alphanumerically by file name
(except that index files will always be listed first within a sub-section). You
will need to manually define your navigation configuration if you would like
your navigation menu sorted differently.

A minimal navigation configuration could look like this:


```yaml
nav:
  - index.md
  - about.md
```


All paths in the navigation configuration must be relative to the `docs_dir`
configuration option. If that option is set to the default value, `docs`, the
source files for the above configuration would be located at `docs/index.md` and
`docs/about.md`.

The above example will result in two navigation items being created at the top
level and with their titles inferred from the contents of the Markdown file or,
if no title is defined within the file, of the file name. To override the title
in the `nav` setting add a title right before the filename.


```yaml
nav:
  - Home: index.md
  - About: about.md
```


Note that if a title is defined for a page in the navigation, that title will be
used throughout the site for that page and will override any title defined
within the page itself.

---

[2] Writing your docs > File layout > Configure Pages and Navigation
source: user-guide/writing-your-docs.md | https://www.mkdocs.org/user-guide/writing-your-docs/#configure-pages-and-navigation | score 0.713

Writing your docs > File layout > Configure Pages and Navigation


Note that if a title is defined for a page in the navigation, that title will be
used throughout the site for that page and will override any title defined
within the page itself.

Navigation sub-sections can be created by listing related pages together under a
section title. For example:


```yaml
nav:
  - Home: index.md
  - User Guide:
    - Writing your docs: writing-your-docs.md
    - Styling your docs: styling-your-docs.md
  - About:
    - License: license.md
    - Release Notes: release-notes.md
```


With the above configuration we have three top level items: "Home", "User Guide"
and "About." "Home" is a link to the homepage for the site. Under the "User
Guide" section two pages are listed: "Writing your docs" and "Styling your
docs." Under the "About" section two more pages are listed: "License" and
"Release Notes."

Note that a section cannot have a page assigned to it. Sections are only
containers for child pages and sub-sections. You may nest sections as deeply as
you like. However, be careful that you don't make it too difficult for your
users to navigate through the site navigation by over-complicating the nesting.
While sections may mirror your directory structure, they do not have to.

---

[3] Configuration > Documentation layout > nav
source: user-guide/configuration.md | https://www.mkdocs.org/user-guide/configuration/#nav | score 0.711

Configuration > Documentation layout > nav

This setting is used to determine the format and layout of the global navigation
for the site. A minimal navigation configuration could look like this:


```yaml
nav:
  - 'index.md'
  - 'about.md'
```


All paths in the navigation configuration must be relative to the
`docs_dir` configuration option. See the section on configuring
pages and navigation for a more detailed breakdown, including how to create
sub-sections.

Navigation items may also include links to external sites. While titles are
optional for internal links, they are required for external links. An external
link may be a full URL or a relative URL. Any path which is not found in the
files is assumed to be an external link. See the section about Meta-Data on
how MkDocs determines the page title of a document.


```yaml
nav:
  - Introduction: 'index.md'
  - 'about.md'
  - 'Issue Tracker': 'https://example.com/'
```


In the above example, the first two items point to local files while the third
points to an external site.

However, sometimes the MkDocs site is hosted in a subdirectory of a project's
site and you may want to link to other parts of the same site without including
the full domain. In that case, you may use an appropriate relative URL.


```yaml
site_url: https://example.com/foo/

nav:
  - Home: '../'
  - 'User Guide': 'user-guide.md'
  - 'Bug Tracker': '/bugs/'
```

---

[4] Writing your docs > File layout > Configure Pages and Navigation
source: user-guide/writing-your-docs.md | https://www.mkdocs.org/user-guide/writing-your-docs/#configure-pages-and-navigation | score 0.708

Writing your docs > File layout > Configure Pages and Navigation

Note that a section cannot have a page assigned to it. Sections are only
containers for child pages and sub-sections. You may nest sections as deeply as
you like. However, be careful that you don't make it too difficult for your
users to navigate through the site navigation by over-complicating the nesting.
While sections may mirror your directory structure, they do not have to.

Any pages not listed in your navigation configuration will still be rendered and
included with the built site, however, they will not be linked from the global
navigation and will not be included in the `previous` and `next` links. Such
pages will be "hidden" unless linked to directly.

---

Related screenshots:
IMAGE: docs/img/color_mode_toggle_menu.png | score 0.275 | shows: color mode toggle menu | used in: user-guide/choosing-your-theme.md
IMAGE: docs/img/search.png | score 0.258 | shows: Screenshot | used in: getting-started.md
~~~~

## How do I deploy my docs to GitHub Pages?

*Needs: Docs only*

~~~~text
[1] Deploying your docs > GitHub Pages > Project Pages
source: user-guide/deploying-your-docs.md | https://www.mkdocs.org/user-guide/deploying-your-docs/#project-pages | score 0.833

Deploying your docs > GitHub Pages > Project Pages

Project Pages sites are simpler as the site files get deployed to a branch
within the project repository (`gh-pages` by default). After you `checkout` the
primary working branch (usually `master`) of the git repository where you
maintain the source documentation for your project, run the following command:


```sh
mkdocs gh-deploy
```


That's it! Behind the scenes, MkDocs will build your docs and use the
ghp-import tool to commit them to the `gh-pages` branch and push the
`gh-pages` branch to GitHub.

Use `mkdocs gh-deploy --help` to get a full list of options available for the
`gh-deploy` command.

Be aware that you will not be able to review the built site before it is pushed
to GitHub. Therefore, you may want to verify any changes you make to the docs
beforehand by using the `build` or `serve` commands and reviewing the built
files locally.

WARNING:
You should never edit files in your pages repository by hand if you're using
the `gh-deploy` command because you will lose your work the next time you
run the command.

WARNING:
If there are untracked files or uncommitted work in the local repository where
`mkdocs gh-deploy` is run, these will be included in the pages that are deployed.

---

[2] Deploying your docs
source: user-guide/deploying-your-docs.md | https://www.mkdocs.org/user-guide/deploying-your-docs/ | score 0.829

Deploying your docs

A basic guide to deploying your docs to various hosting providers

GitHub Pages
If you host the source code for a project on GitHub, you can easily use
GitHub Pages to host the documentation for your project. There are two basic

Pages sites. They are nearly identical but have some important differences,
which require a different work flow when deploying.

---

[3] Deploying your docs > GitHub Pages > Organization and User Pages
source: user-guide/deploying-your-docs.md | https://www.mkdocs.org/user-guide/deploying-your-docs/#organization-and-user-pages | score 0.821

Deploying your docs > GitHub Pages > Organization and User Pages

User and Organization Pages sites are not tied to a specific project, and the
site files are deployed to the `master` branch in a dedicated repository named
with the GitHub account name. Therefore, you need working copies of two
repositories on our local system. For example, consider the following file
structure:


```text
my-project/
    mkdocs.yml
    docs/
orgname.github.io/
```


After making and verifying updates to your project you need to change
directories to the `orgname.github.io` repository and call the
`mkdocs gh-deploy` command from there:


```sh
cd ../orgname.github.io/
mkdocs gh-deploy --config-file ../my-project/mkdocs.yml --remote-branch master
```


Note that you need to explicitly point to the `mkdocs.yml` configuration file as
it is no longer in the current working directory. You also need to inform the
deploy script to commit to the `master` branch. You may override the default
with the remote_branch configuration setting, but if you forget to change
directories before running the deploy script, it will commit to the `master`
branch of your project, which you probably don't want.

---

[4] Deploying your docs > GitHub Pages > Custom Domains
source: user-guide/deploying-your-docs.md | https://www.mkdocs.org/user-guide/deploying-your-docs/#custom-domains | score 0.817

Deploying your docs > GitHub Pages > Custom Domains

GitHub Pages includes support for using a Custom Domain for your site. In
addition to the steps documented by GitHub, you need to take one additional step
so that MkDocs will work with your custom domain. You need to add a `CNAME` file
to the root of your docs_dir. The file must contain a single bare domain or
subdomain on a single line (see MkDocs' own CNAME file as an example). You may
create the file manually, or use GitHub's web interface to set up the custom
domain (under Settings / Custom Domain). If you use the web interface, GitHub
will create the `CNAME` file for you and save it to the root of your "pages"
branch. So that the file does not get removed the next time you deploy, you need
to copy the file to your `docs_dir`. With the file properly included in your
`docs_dir`, MkDocs will include the file in your built site and push it to your
"pages" branch each time you run the `gh-deploy` command.

If you are having problems getting a custom domain to work, see GitHub's
documentation on Troubleshooting custom domains.

---

Related screenshots:
IMAGE: docs/img/color_mode_toggle_menu.png | score 0.298 | shows: color mode toggle menu | used in: user-guide/choosing-your-theme.md
IMAGE: docs/img/mkdocs_theme_light_mode.png | score 0.279 | shows: MkDocs theme in light mode | used in: user-guide/choosing-your-theme.md
~~~~

## How do I let users switch between light and dark mode in the mkdocs theme?

*Needs: Docs + screenshot*

~~~~text
[1] Choosing your Theme > mkdocs
source: user-guide/choosing-your-theme.md | https://www.mkdocs.org/user-guide/choosing-your-theme/#mkdocs | score 0.792

Choosing your Theme > mkdocs

The default theme, which was built as a custom Bootstrap theme, supports almost
every feature of MkDocs.

  (screenshot: MkDocs theme in light mode)

  (screenshot: MkDocs theme in dark mode)

In addition to the default theme configuration options, the `mkdocs` theme
supports the following options:

*   **`color_mode`**: Set the default color mode for the theme to one of `light`,
`dark`, or `auto`. The `auto` mode will switch to `light` or `dark` based on
the system configuration of the user's device. Default: `light`.

*   **`user_color_mode_toggle`**: Enable a toggle menu in the navigation bar
which allows users to select their preferred `color_mode` (light, dark, auto)
from within the browser and save their preference for future page loads. The
default selection of the toggle menu on first page load is the value set to
`color_mode`. Default: `false`.

(screenshot: color mode toggle menu)

*   **`nav_style`**: Adjust the visual style of the top navigation bar. Set to
one of `primary`, `dark` or `light`. Default: `primary`. This option is
independent of the `color_mode` option and must be defined separately.

*   **`highlightjs`**: Enables highlighting of source code in code blocks using
the highlight.js JavaScript library. Default: `True`.

*   **`hljs_style`**: The highlight.js library provides many different styles
(color variations) for highlighting source code in code blocks. Set this to
the name of the desired style when in `light` mode. Default: `github`.

---

[2] Choosing your Theme
source: user-guide/choosing-your-theme.md | https://www.mkdocs.org/user-guide/choosing-your-theme/ | score 0.681

Choosing your Theme

Selecting and configuring a theme.

MkDocs includes two built-in themes (mkdocs and
readthedocs), as documented below. However, many third party
themes are available to choose from as well.

To choose a theme, set the theme configuration option in your `mkdocs.yml`
config file.


```yaml
theme:
  name: readthedocs
```

---

[3] Customizing Your Theme > Using the theme custom_dir
source: user-guide/customizing-your-theme.md | https://www.mkdocs.org/user-guide/customizing-your-theme/#using-the-theme-custom_dir | score 0.666

Customizing Your Theme > Using the theme custom_dir

The `theme.custom_dir` configuration option can be used to point
to a directory of files which override the files in a parent theme. The parent
theme would be the theme defined in the `theme.name` configuration
option. Any file in the `custom_dir` with the same name as a file in the
parent theme will replace the file of the same name in the parent theme. Any
additional files in the `custom_dir` will be added to the parent theme. The
contents of the `custom_dir` should mirror the directory structure of the
parent theme. You may include templates, JavaScript files, CSS files, images,
fonts, or any other media included in a theme.

NOTE:
For this to work, the `theme.name` setting must be set to a known
installed theme. If the `name` setting is instead set to `null` (or not
defined), then there is no theme to override and the contents of the
`custom_dir` must be a complete, standalone theme. See the Theme
Developer Guide for more information.

For example, the mkdocs theme (browse source), contains the following
directory structure (in part):


```text
- css\
- fonts\
- img\
  - favicon.ico
  - grid.png
- js\
- 404.html
- base.html
- content.html
- nav-sub.html
- nav.html
- toc.html
```


To override any of the files contained in that theme, create a new directory
next to your `docs_dir`:


```bash
mkdir custom_theme
```


And then point your `mkdocs.yml` configuration file at the new directory:


```yaml
theme:
  name: mkdocs
  custom_dir: custom_theme/
```

---

[4] Choosing your Theme > readthedocs
source: user-guide/choosing-your-theme.md | https://www.mkdocs.org/user-guide/choosing-your-theme/#readthedocs | score 0.658

Choosing your Theme > readthedocs

A clone of the default theme used by the Read the Docs service, which offers
the same restricted feature set as its parent theme. Like its parent theme, only
two levels of navigation are supported.

(screenshot: ReadTheDocs)

In addition to the default theme configuration options, the `readthedocs`
theme supports the following options:

*   **`highlightjs`**: Enables highlighting of source code in code blocks using
the highlight.js JavaScript library. Default: `True`.

*   **`hljs_languages`**: By default, highlight.js only supports 23 common
languages. List additional languages here to include support for them.


```yaml
theme:
  name: readthedocs
  highlightjs: true
  hljs_languages:
    - yaml
    - rust
```


*   **`analytics`**: Defines configuration options for an analytics service.

*   **`gtag`**: To enable Google Analytics, set to a Google Analytics v4
tracking ID, which uses the `G-` format. See Google's documentation to
Set up Analytics for a website and/or app (GA4) or to
Upgrade to a Google Analytics 4 property.


```yaml
theme:
  name: readthedocs
  analytics:
    gtag: G-ABC123
```


    When set to the default (`null`) Google Analytics is disabled for the

*   **`anonymize_ip`**: To enable anonymous IP address for Google Analytics,
    set this to `True`. Default: `False`.

---

Related screenshots:
IMAGE: docs/img/color_mode_toggle_menu.png | score 0.334 | shows: color mode toggle menu | used in: user-guide/choosing-your-theme.md
IMAGE: docs/img/mkdocs_theme_dark_mode.png | score 0.305 | shows: MkDocs theme in dark mode | used in: user-guide/choosing-your-theme.md
~~~~

## What's today's date?

*Needs: Time only*

~~~~text
[1] Configuration > Special YAML tags > Paths relative to the current file or site
source: user-guide/configuration.md | https://www.mkdocs.org/user-guide/configuration/#paths-relative-to-the-current-file-or-site | score 0.548

Configuration > Special YAML tags > Paths relative to the current file or site


This allows the pymdownx.snippets extension to include files relative to the current Markdown file, which without this tag it would have no way of knowing.
NOTE: Even for the default case, any extension's base path is technically the *current working directory* although the assumption is that it's the *directory of mkdocs.yml*. So even if you don't want the paths to be relative, to improve the default behavior, always prefer to use this idiom:

```yaml
markdown_extensions:
  - pymdownx.snippets:
  base_path: !relative $config_dir  # Relative to the root directory with mkdocs.yml
```

---

[2] Configuration > Live Reloading > dev_addr
source: user-guide/configuration.md | https://www.mkdocs.org/user-guide/configuration/#dev_addr | score 0.548

Configuration > Live Reloading > dev_addr

Determines the address used when running `mkdocs serve`. Must be of the format
`IP:PORT`.

Allows a custom default to be set without the need to pass it through the
`--dev-addr` option every time the `mkdocs serve` command is called.

**default**: `'127.0.0.1:8000'`

See also: site_url.

---

[3] Localizing Your Theme > Supported locales
source: user-guide/localizing-your-theme.md | https://www.mkdocs.org/user-guide/localizing-your-theme/#supported-locales | score 0.545

Localizing Your Theme > Supported locales

In most cases a locale is designated by the ISO-639-1 (2-letter) abbreviation
for your language. However, a locale may also include a territory (or region or
county) code as well. The language and territory must be separated by an
underscore. For example, some possible locales for English might include `en`,
`en_AU`, `en_GB`, and `en_US`.

For a list of locales supported by the theme you are using, see that theme's
documentation.

- mkdocs
- readthedocs

WARNING:
If you configure a language locale which is not yet supported by the theme
that you are using, MkDocs will fall back to the theme's default locale.

---

[4] Writing your docs > Writing with Markdown > Meta-Data
source: user-guide/writing-your-docs.md | https://www.mkdocs.org/user-guide/writing-your-docs/#meta-data | score 0.544

Writing your docs > Writing with Markdown > Meta-Data

```text
---
title: My Document
summary: A brief description of my document.
authors:
    - Waylan Limberg
    - Tom Christie
date: 2018-07-10
some_url: https://example.com
---
This is the first paragraph of the document.
```


YAML is able to detect data types. Therefore, in the above example, the values
of `title`, `summary` and `some_url` are strings, the value of `authors` is a
list of strings and the value of `date` is a `datetime.date` object. Note that
the YAML keys are case sensitive and MkDocs expects keys to be all lowercase.
The top level of the YAML must be a collection of key/value pairs, which results
in a Python `dict` being returned. If any other type is returned or the YAML
parser encounters an error, then MkDocs does not recognize the section as
meta-data, the page's `meta` attribute will be empty, and the section is not
removed from the document.

#### MultiMarkdown Style Meta-Data

MultiMarkdown style meta-data uses a format first introduced by the
MultiMarkdown project. The data consists of a series of keywords and values
defined at the beginning of a Markdown document, like this:


```text
Title:   My Document
Summary: A brief description of my document.
Authors: Waylan Limberg
         Tom Christie
Date:    January 23, 2018
blank-value:
some_url: https://example.com

This is the first paragraph of the document.
```
~~~~

## What time is it in Cairo right now?

*Needs: Time only*

~~~~text
[1] Choosing your Theme > mkdocs
source: user-guide/choosing-your-theme.md | https://www.mkdocs.org/user-guide/choosing-your-theme/#mkdocs | score 0.480

Choosing your Theme > mkdocs

```yaml
theme:
  name: mkdocs
  shortcuts:
    help: 191    # ?
    next: 78     # n
    previous: 80 # p
    search: 83   # s
```


All values must be numeric key codes. It is best to use keys that are
available on all keyboards. You may use https://keycode.info/ to determine
the key code for a given key.

*   **`help`**: Display a help modal that lists the keyboard shortcuts.
    Default: `191` (&quest;)

*   **`next`**: Navigate to the "next" page. Default: `78` (n)

*   **`previous`**: Navigate to the "previous" page. Default: `80` (p)

*   **`search`**: Display the search modal. Default: `83` (s)

*   **`navigation_depth`**: The maximum depth of the navigation tree in the
sidebar. Default: `2`.

*   **`locale`**: The locale (language/location) used to
build the theme. If your locale is not yet supported, it will fall back
to the default.

The following locales are supported by this theme:

* `en`: English (default)
* (see the list of existing directories `mkdocs/themes/mkdocs/locales/*/`)

See the guide on localizing your theme for more information.

---

[2] Configuration > Special YAML tags > Paths relative to the current file or site
source: user-guide/configuration.md | https://www.mkdocs.org/user-guide/configuration/#paths-relative-to-the-current-file-or-site | score 0.479

Configuration > Special YAML tags > Paths relative to the current file or site


This allows the pymdownx.snippets extension to include files relative to the current Markdown file, which without this tag it would have no way of knowing.
NOTE: Even for the default case, any extension's base path is technically the *current working directory* although the assumption is that it's the *directory of mkdocs.yml*. So even if you don't want the paths to be relative, to improve the default behavior, always prefer to use this idiom:

```yaml
markdown_extensions:
  - pymdownx.snippets:
  base_path: !relative $config_dir  # Relative to the root directory with mkdocs.yml
```

---

[3] Configuration > Live Reloading > watch
source: user-guide/configuration.md | https://www.mkdocs.org/user-guide/configuration/#watch | score 0.476

Configuration > Live Reloading > watch

Determines additional directories to watch when running `mkdocs serve`.
Configuration is a YAML list.


```yaml
watch:
  - directory_a
  - directory_b
```


Allows a custom default to be set without the need to pass it through the `-w`/`--watch`
option every time the `mkdocs serve` command is called.
NOTE:
The paths provided via the configuration file are relative to the configuration file.
The paths provided via the `-w`/`--watch` CLI parameters are not.

---

[4] Configuration > Live Reloading > dev_addr
source: user-guide/configuration.md | https://www.mkdocs.org/user-guide/configuration/#dev_addr | score 0.464

Configuration > Live Reloading > dev_addr

Determines the address used when running `mkdocs serve`. Must be of the format
`IP:PORT`.

Allows a custom default to be set without the need to pass it through the
`--dev-addr` option every time the `mkdocs serve` command is called.

**default**: `'127.0.0.1:8000'`

See also: site_url.
~~~~

## Give me the `copyright` line for my mkdocs.yml with the current year.

*Needs: Both tools*

~~~~text
[1] Configuration > Project information > copyright
source: user-guide/configuration.md | https://www.mkdocs.org/user-guide/configuration/#copyright | score 0.678

Configuration > Project information > copyright

Set the copyright information to be included in the documentation by the theme.

**default**: `null`

remote_branch
Set the remote branch to commit to when using `gh-deploy` to deploy to GitHub
Pages. This option can be overridden by a command line option in `gh-deploy`.

**default**: `gh-pages`

---

[2] Writing your docs > Writing with Markdown > Meta-Data
source: user-guide/writing-your-docs.md | https://www.mkdocs.org/user-guide/writing-your-docs/#meta-data | score 0.653

Writing your docs > Writing with Markdown > Meta-Data

```text
Title:   My Document
Summary: A brief description of my document.
Authors: Waylan Limberg
         Tom Christie
Date:    January 23, 2018
blank-value:
some_url: https://example.com

This is the first paragraph of the document.
```


The keywords are case-insensitive and may consist of letters, numbers,
underscores and dashes and must end with a colon. The values consist of anything
following the colon on the line and may even be blank.

If a line is indented by 4 or more spaces, that line is assumed to be an
additional line of the value for the previous keyword. A keyword may have as
many lines as desired. All lines are joined into a single string.

The first blank line ends all meta-data for the document. Therefore, the first
line of a document must not be blank.

NOTE:
MkDocs does not support YAML style delimiters (`---` or `...`) for
MultiMarkdown style meta-data. In fact, MkDocs relies on the the presence or
absence of the delimiters to determine whether YAML style meta-data or
MultiMarkdown style meta-data is being used. If the delimiters are
detected, but the content between the delimiters is not valid YAML
meta-data, MkDocs does not attempt to parse the content as MultiMarkdown
style meta-data.

---

[3] Writing your docs > Writing with Markdown > Meta-Data
source: user-guide/writing-your-docs.md | https://www.mkdocs.org/user-guide/writing-your-docs/#meta-data | score 0.644

Writing your docs > Writing with Markdown > Meta-Data

```text
---
title: My Document
summary: A brief description of my document.
authors:
    - Waylan Limberg
    - Tom Christie
date: 2018-07-10
some_url: https://example.com
---
This is the first paragraph of the document.
```


YAML is able to detect data types. Therefore, in the above example, the values
of `title`, `summary` and `some_url` are strings, the value of `authors` is a
list of strings and the value of `date` is a `datetime.date` object. Note that
the YAML keys are case sensitive and MkDocs expects keys to be all lowercase.
The top level of the YAML must be a collection of key/value pairs, which results
in a Python `dict` being returned. If any other type is returned or the YAML
parser encounters an error, then MkDocs does not recognize the section as
meta-data, the page's `meta` attribute will be empty, and the section is not
removed from the document.

#### MultiMarkdown Style Meta-Data

MultiMarkdown style meta-data uses a format first introduced by the
MultiMarkdown project. The data consists of a series of keywords and values
defined at the beginning of a Markdown document, like this:


```text
Title:   My Document
Summary: A brief description of my document.
Authors: Waylan Limberg
         Tom Christie
Date:    January 23, 2018
blank-value:
some_url: https://example.com

This is the first paragraph of the document.
```

---

[4] Writing your docs > Writing with Markdown > Internal links
source: user-guide/writing-your-docs.md | https://www.mkdocs.org/user-guide/writing-your-docs/#internal-links | score 0.643

Writing your docs > Writing with Markdown > Internal links

```text
mkdocs.yml
docs/
    CNAME
    index.md
    about.md
    license.md
    img/
        screenshot.png
```


To include images in your documentation source files, simply use any of the
regular Markdown image syntaxes:


```Markdown
Cupcake indexer is a snazzy new project for indexing small cakes.

![Screenshot](img/screenshot.png)

*Above: Cupcake indexer in progress*
```


Your image will now be embedded when you build the documentation, and should
also be previewed if you're working on the documentation with a Markdown editor.

#### Linking from raw HTML

Markdown allows document authors to fall back to raw HTML when the Markdown
syntax does not meets the author's needs. MkDocs does not limit Markdown in this
regard. However, as all raw HTML is ignored by the Markdown parser, MkDocs is
not able to validate or convert links contained in raw HTML. When including
internal links within raw HTML, you will need to manually format the link
appropriately for the rendered document.

---

Related screenshots:
IMAGE: docs/img/readthedocs.png | score 0.282 | shows: ReadTheDocs; Screenshot | used in: getting-started.md, user-guide/choosing-your-theme.md
IMAGE: docs/img/multipage.png | score 0.281 | shows: Screenshot | used in: getting-started.md
~~~~

## Hi, what can you help me with?

*Needs: No tool*

~~~~text
[1] Choosing your Theme > mkdocs
source: user-guide/choosing-your-theme.md | https://www.mkdocs.org/user-guide/choosing-your-theme/#mkdocs | score 0.592

Choosing your Theme > mkdocs

```yaml
theme:
  name: mkdocs
  shortcuts:
    help: 191    # ?
    next: 78     # n
    previous: 80 # p
    search: 83   # s
```


All values must be numeric key codes. It is best to use keys that are
available on all keyboards. You may use https://keycode.info/ to determine
the key code for a given key.

*   **`help`**: Display a help modal that lists the keyboard shortcuts.
    Default: `191` (&quest;)

*   **`next`**: Navigate to the "next" page. Default: `78` (n)

*   **`previous`**: Navigate to the "previous" page. Default: `80` (p)

*   **`search`**: Display the search modal. Default: `83` (s)

*   **`navigation_depth`**: The maximum depth of the navigation tree in the
sidebar. Default: `2`.

*   **`locale`**: The locale (language/location) used to
build the theme. If your locale is not yet supported, it will fall back
to the default.

The following locales are supported by this theme:

* `en`: English (default)
* (see the list of existing directories `mkdocs/themes/mkdocs/locales/*/`)

See the guide on localizing your theme for more information.

---

[2] Writing your docs > Writing with Markdown > Internal links
source: user-guide/writing-your-docs.md | https://www.mkdocs.org/user-guide/writing-your-docs/#internal-links | score 0.575

Writing your docs > Writing with Markdown > Internal links

Base level for headers. Default: `1`.

This setting allows the header levels to be automatically adjusted to fit
within the hierarchy of your HTML templates. For example, if the Markdown
text for a page should not contain any headers higher than level 2 (``),
do:


```yaml
markdown_extensions:
  - toc:
      baselevel: 2
```


Then any headers in your document would be increased by 1. For example, the
header `# Header` would be rendered as a level 2 header (``) in the HTML
output.

*   **`separator`**

Word separator. Default: `-`.

Character which replaces white-space in generated IDs. If you prefer
underscores, then do:


```yaml
markdown_extensions:
  - toc:
      separator: "_"
```


Note that if you would like to define multiple of the above settings, you must
do so under a single `toc` entry in the `markdown_extensions` configuration
option.


```yml
markdown_extensions:
  - toc:
      permalink: "#"
      baselevel: 2
      separator: "_"
```


#### Linking to images and media

As well as the Markdown source files, you can also include other file types in
your documentation, which will be copied across when generating your
documentation site. These might include images and other media.

For example, if your project documentation needed to include a GitHub Pages
CNAME file and a PNG formatted screenshot image then your file layout might
look as follows:


```text
mkdocs.yml
docs/
    CNAME
    index.md
    about.md
    license.md
    img/
        screenshot.png
```

---

[3] Writing your docs > File layout > Configure Pages and Navigation
source: user-guide/writing-your-docs.md | https://www.mkdocs.org/user-guide/writing-your-docs/#configure-pages-and-navigation | score 0.574

Writing your docs > File layout > Configure Pages and Navigation


Note that if a title is defined for a page in the navigation, that title will be
used throughout the site for that page and will override any title defined
within the page itself.

Navigation sub-sections can be created by listing related pages together under a
section title. For example:


```yaml
nav:
  - Home: index.md
  - User Guide:
    - Writing your docs: writing-your-docs.md
    - Styling your docs: styling-your-docs.md
  - About:
    - License: license.md
    - Release Notes: release-notes.md
```


With the above configuration we have three top level items: "Home", "User Guide"
and "About." "Home" is a link to the homepage for the site. Under the "User
Guide" section two pages are listed: "Writing your docs" and "Styling your
docs." Under the "About" section two more pages are listed: "License" and
"Release Notes."

Note that a section cannot have a page assigned to it. Sections are only
containers for child pages and sub-sections. You may nest sections as deeply as
you like. However, be careful that you don't make it too difficult for your
users to navigate through the site navigation by over-complicating the nesting.
While sections may mirror your directory structure, they do not have to.

---

[4] Configuration > Formatting options > hooks
source: user-guide/configuration.md | https://www.mkdocs.org/user-guide/configuration/#hooks | score 0.572

Configuration > Formatting options > hooks

```diff
-plugins:
-  - mkdocs-simple-hooks:
-      hooks:
-        on_page_markdown: 'my_hooks:on_page_markdown'
+hooks:
+  - my_hooks.py
```

NEW: **New in MkDocs 1.6.**
If a hook file has a file `foo.py` adjacent to it, it can use the normal Python syntax `import foo` to access its functions.
In older versions of MkDocs, a workaround was necessary to make this work - adding the path to `sys.path`.

---

Related screenshots:
IMAGE: docs/img/win-py-install.png | score 0.241 | shows: Add Python to PATH | used in: user-guide/installation.md
IMAGE: docs/img/site-name.png | score 0.240 | shows: The site_name setting | used in: getting-started.md
~~~~

## How do I make MkDocs send me an email after every build?

*Needs: Not in the docs*

~~~~text
[1] Choosing your Theme > readthedocs
source: user-guide/choosing-your-theme.md | https://www.mkdocs.org/user-guide/choosing-your-theme/#readthedocs | score 0.554

Choosing your Theme > readthedocs

*   **`anonymize_ip`**: To enable anonymous IP address for Google Analytics,
    set this to `True`. Default: `False`.

*   **`include_homepage_in_sidebar`**: Lists the homepage in the sidebar menu. As
MkDocs requires that the homepage be listed in the `nav` configuration
option, this setting allows the homepage to be included or excluded from
the sidebar. Note that the site name/logo always links to the homepage.
Default: `True`.

*   **`prev_next_buttons_location`**: One of `bottom`, `top`, `both` , or `none`.
Displays the “Next” and “Previous” buttons accordingly. Default: `bottom`.

*   **`navigation_depth`**: The maximum depth of the navigation tree in the
sidebar. Default: `4`.

*   **`collapse_navigation`**: Only include the page section headers in the
sidebar for the current page. Default: `True`.

*   **`titles_only`**: Only include page titles in the sidebar, excluding all
section headers for all pages. Default: `False`.

*   **`sticky_navigation`**: If True, causes the sidebar to scroll with the main
page content as you scroll the page. Default: `True`.

*   **`locale`**: The locale (language/location) used to
build the theme. If your locale is not yet supported, it will fall back
to the default.

The following locales are supported by this theme:

* `en`: English (default)
* (see the list of existing directories `mkdocs/themes/readthedocs/locales/*/`)

See the guide on localizing your theme for more information.

---

[2] Configuration > Live Reloading > strict
source: user-guide/configuration.md | https://www.mkdocs.org/user-guide/configuration/#strict | score 0.536

Configuration > Live Reloading > strict

Determines how warnings are handled. Set to `true` to halt processing when a
warning is raised. Set to `false` to print a warning and continue processing.

This is also available as a command line flag: `--strict`.

**default**: `false`

---

[3] Deploying your docs > GitHub Pages > Custom Domains
source: user-guide/deploying-your-docs.md | https://www.mkdocs.org/user-guide/deploying-your-docs/#custom-domains | score 0.534

Deploying your docs > GitHub Pages > Custom Domains

GitHub Pages includes support for using a Custom Domain for your site. In
addition to the steps documented by GitHub, you need to take one additional step
so that MkDocs will work with your custom domain. You need to add a `CNAME` file
to the root of your docs_dir. The file must contain a single bare domain or
subdomain on a single line (see MkDocs' own CNAME file as an example). You may
create the file manually, or use GitHub's web interface to set up the custom
domain (under Settings / Custom Domain). If you use the web interface, GitHub
will create the `CNAME` file for you and save it to the root of your "pages"
branch. So that the file does not get removed the next time you deploy, you need
to copy the file to your `docs_dir`. With the file properly included in your
`docs_dir`, MkDocs will include the file in your built site and push it to your
"pages" branch each time you run the `gh-deploy` command.

If you are having problems getting a custom domain to work, see GitHub's
documentation on Troubleshooting custom domains.

---

[4] Deploying your docs > Other Providers
source: user-guide/deploying-your-docs.md | https://www.mkdocs.org/user-guide/deploying-your-docs/#other-providers | score 0.532

Deploying your docs > Other Providers

Any hosting provider which can serve static files can be used to serve
documentation generated by MkDocs. While it would be impossible to document how
to upload the docs to every hosting provider out there, the following guidelines
should provide some general assistance.

When you build your site (using the `mkdocs build` command), all of the files
are written to the directory assigned to the site_dir configuration option
(defaults to `"site"`) in your `mkdocs.yaml` config file. Generally, you will
simply need to copy the contents of that directory to the root directory of your
hosting provider's server. Depending on your hosting provider's setup, you may
need to use a graphical or command line ftp, ssh or scp client to transfer
the files.

For example, a typical set of commands from the command line might look
something like this:


```sh
mkdocs build
scp -r ./site user@host:/path/to/server/root
```


Of course, you will need to replace `user` with the username you have with your
hosting provider and `host` with the appropriate domain name. Additionally, you
will need to adjust the `/path/to/server/root` to match the configuration of
your hosts' file system.

See your host's documentation for specifics. You will likely want to search
their documentation for "ftp" or "uploading site".

---

Related screenshots:
IMAGE: docs/img/screenshot.png | score 0.300 | shows: Screenshot; The MkDocs live server | used in: getting-started.md, user-guide/writing-your-docs.md
IMAGE: docs/img/readthedocs.png | score 0.295 | shows: ReadTheDocs; Screenshot | used in: getting-started.md, user-guide/choosing-your-theme.md
~~~~
