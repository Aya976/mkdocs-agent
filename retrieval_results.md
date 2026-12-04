# Retrieval results (top 3, cosine similarity)

## Q: How do I add a page to the navigation?

**1. Writing your docs > File layout > Configure Pages and Navigation**  (`writing-your-docs.md`, score 0.727)

```text
[Writing your docs > File layout > Configure Pages and Navigation]
### Configure Pages and Navigation

The nav configuration setting in your `mkdocs.yml` file
defines which pages are included in the global site navigation menu as well as
the structure of that menu. If not provided, the navigation will be
automatically created by discovering all the Markdown files in the
documentation directory. An automatically created
navigation configuration will always be sorted alphanumerically by file name
(except that index files will always be listed first within a sub-section). You
will need to manually define your navigation configuration if you would like
your navigation menu sorted differently.

A
...
```

**2. Configuration > Documentation layout > nav**  (`configuration.md`, score 0.692)

```text
[Configuration > Documentation layout > nav]
### nav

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
link may be a full URL or a relative URL. Any path which is not found
...
```

**3. Configuration > Configuration Inheritance**  (`configuration.md`, score 0.668)

```text
[Configuration > Configuration Inheritance]
As the nav configuration is made up of nested lists, this means that you
cannot merge navigation items. Of course, you can replace the entire `nav`
configuration with a new one. However, it is generally expected that the entire
navigation would be defined in the primary configuration file for a project.

WARNING:
As a reminder, all path based configuration options must be relative to the
primary configuration file and MkDocs does not alter the paths when merging.
Therefore, defining paths in a parent file which is inherited by multiple
different sites may not work as expected. It is generally best to define
path based options in the primary configu
...
```

## Q: What's today's date?

**1. Writing your docs > Writing with Markdown > Meta-Data**  (`writing-your-docs.md`, score 0.543)

```text
[Writing your docs > Writing with Markdown > Meta-Data]
### Meta-Data

MkDocs includes support for both YAML and MultiMarkdown style meta-data (often
called front-matter). Meta-data consists of a series of keywords and values
defined at the beginning of a Markdown document, which are stripped from the
document prior to it being processing by Python-Markdown. The key/value pairs
are passed by MkDocs to the page template. Therefore, if a theme includes
support, the values of any keys can be displayed on the page or used to control
the page rendering. See your theme's documentation for information about which
keys may be supported, if any.

In addition to displaying information in a template, M
...
```

**2. MkDocs Installation > Requirements**  (`installation.md`, score 0.542)

```text
[MkDocs Installation > Requirements]
## Requirements

MkDocs requires a recent version of Python and the Python package
manager, pip, to be installed on your system.

You can check if you already have these installed from the command line:

```console
$ python --version
Python 3.8.2
$ pip --version
pip 20.0.2 from /usr/local/lib/python3.8/site-packages/pip (python 3.8)
```

If you already have those packages installed, you may skip down to Installing
MkDocs.
```

**3. Configuration**  (`configuration.md`, score 0.535)

```text
[Configuration]
Guide to all available configuration settings.
```

## Q: Give me the `copyright` line for my mkdocs.yml with the current year.

**1. Configuration > Project information > copyright**  (`configuration.md`, score 0.725)

```text
[Configuration > Project information > copyright]
### copyright

Set the copyright information to be included in the documentation by the theme.

default: `null`
```

**2. Writing your docs > Writing with Markdown > Meta-Data**  (`writing-your-docs.md`, score 0.676)

```text
[Writing your docs > Writing with Markdown > Meta-Data]
### Meta-Data

MkDocs includes support for both YAML and MultiMarkdown style meta-data (often
called front-matter). Meta-data consists of a series of keywords and values
defined at the beginning of a Markdown document, which are stripped from the
document prior to it being processing by Python-Markdown. The key/value pairs
are passed by MkDocs to the page template. Therefore, if a theme includes
support, the values of any keys can be displayed on the page or used to control
the page rendering. See your theme's documentation for information about which
keys may be supported, if any.

In addition to displaying information in a template, M
...
```

**3. MkDocs Installation > Installing MkDocs**  (`installation.md`, score 0.667)

```text
[MkDocs Installation > Installing MkDocs]
## Installing MkDocs

Install the `mkdocs` package using pip:

```bash
pip install mkdocs
```

You should now have the `mkdocs` command installed on your system. Run `mkdocs
--version` to check that everything worked okay.

```console
$ mkdocs --version
mkdocs, version 1.2.0 from /usr/local/lib/python3.8/site-packages/mkdocs (Python 3.8)
```

NOTE:
If you would like manpages installed for MkDocs, the click-man tool can
generate and install them for you. Simply run the following two commands:

```bash
pip install click-man
click-man --target path/to/man/pages mkdocs
```

See the click-man documentation for an explanation of why manpages are
not automa
...
```

## Q: Hi, what can you help me with?

**1. Configuration**  (`configuration.md`, score 0.617)

```text
[Configuration]
Guide to all available configuration settings.
```

**2. Deploying your docs**  (`deploying-your-docs.md`, score 0.605)

```text
[Deploying your docs]
A basic guide to deploying your docs to various hosting providers
```

**3. Writing your docs**  (`writing-your-docs.md`, score 0.597)

```text
[Writing your docs]
How to layout and write your Markdown source files.
```

## Q: How do I deploy my site to GitHub Pages?

**1. Deploying your docs > GitHub Pages > Project Pages**  (`deploying-your-docs.md`, score 0.754)

```text
[Deploying your docs > GitHub Pages > Project Pages]
### Project Pages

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

Be aware that you will
...
```

**2. Deploying your docs > GitHub Pages > Organization and User Pages**  (`deploying-your-docs.md`, score 0.727)

```text
[Deploying your docs > GitHub Pages > Organization and User Pages]
### Organization and User Pages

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
mkdocs gh-d
...
```

**3. Deploying your docs > GitHub Pages**  (`deploying-your-docs.md`, score 0.727)

```text
[Deploying your docs > GitHub Pages]
## GitHub Pages

If you host the source code for a project on GitHub, you can easily use
GitHub Pages to host the documentation for your project. There are two basic

Pages sites. They are nearly identical but have some important differences,
which require a different work flow when deploying.
```

## Q: How do I change the theme to readthedocs?

**1. Choosing your Theme > readthedocs**  (`choosing-your-theme.md`, score 0.786)

```text
[Choosing your Theme > readthedocs]
## readthedocs

A clone of the default theme used by the Read the Docs service, which offers
the same restricted feature set as its parent theme. Like its parent theme, only
two levels of navigation are supported.

ReadTheDocs

In addition to the default theme configuration options, the `readthedocs`
theme supports the following options:

*   `highlightjs`: Enables highlighting of source code in code blocks using
    the highlight.js JavaScript library. Default: `True`.

*   `hljs_languages`: By default, highlight.js only supports 23 common
    languages. List additional languages here to include support for them.

    ```yaml
    theme:
      name: readth
...
```

**2. Choosing your Theme**  (`choosing-your-theme.md`, score 0.773)

```text
[Choosing your Theme]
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
```

**3. Choosing your Theme > mkdocs**  (`choosing-your-theme.md`, score 0.719)

```text
[Choosing your Theme > mkdocs]
## mkdocs

The default theme, which was built as a custom Bootstrap theme, supports almost
every feature of MkDocs.

In addition to the default theme configuration options, the `mkdocs` theme
supports the following options:

*   `color_mode`: Set the default color mode for the theme to one of `light`,
    `dark`, or `auto`. The `auto` mode will switch to `light` or `dark` based on
    the system configuration of the user's device. Default: `light`.

*   `user_color_mode_toggle`: Enable a toggle menu in the navigation bar
    which allows users to select their preferred `color_mode` (light, dark, auto)
    from within the browser and save their preference for fu
...
```
