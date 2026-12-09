<img src="assets/logo.svg" width="96" height="96" alt="Engineering Project OS logo">

# Engineering Project OS

I change my mind halfway through a feature. Sometimes twice. On Friday I'd like to open a new Codex chat and say "let's build it" without having to explain what we decided on Tuesday, what I changed on Wednesday and which of my two excellent ideas it should now kindly ignore.

That's my particular brand of developer laziness. I still want to make the decisions. I'd just like Codex to keep the notes.

Project OS gives Codex a place in your repository to do that as you work. When you come back, it can find the decision that replaced the old one, the idea you put off until after launch or the test that caught a familiar bug. You talk to Codex the way you usually do. There's no summary for you to write before closing the chat.

We tried it with a change I'd actually asked for. I picked a fix, changed my mind and left the code for later. In a fresh chat, ordinary Codex and Codex with 2.3.0 both built my first idea. With 3.0 it built the second one. [What happened on both screens and what those extra 38 seconds bought me](EFFICIENCY.md).

<a id="legacy-directory"></a>

[Install Engineering Project OS from the Directory](https://chatgpt.com/plugins/plugins_6aa793523ba481918ea921c5438d98c9). Already using Project OS? [Upgrade your existing project to 3.0.1](docs/SETUP.md#upgrade-to-301). The [setup guide](docs/SETUP.md) also covers GitHub and standalone installations.

<a id="what-it-gives-a-developer"></a>
<a id="what-is-installed"></a>

## Start in Codex

Open your project in Codex and ask it to show you what connecting it would change.

~~~text
$project-os Help me connect this repository. Preserve its existing instructions and show me the changes first.
~~~

If the preview looks right, tell Codex to apply it. Open a new chat in the same project to load the instructions. You only need to connect the project once.

<a id="what-that-looks-like-in-practice"></a>
<a id="keep-green-honest"></a>
<a id="add-a-thought-while-work-is-running"></a>
<a id="continue-a-long-codex-task"></a>

## Try it in the next chat

Take a feature you're already working on. Suppose you've agreed to put customer names on a list. Then somebody mentions that the list will hang by the front door. Tell Codex what you'd say to a colleague:

~~~text
Actually, use booking numbers on the list by the door. Keep the names on the staff copy. We can do the code later.
~~~

Close the chat. In a new one, try "Let's do that list for the front door." See what it prints and how much of Tuesday you had to explain again. If Codex only has a discussion on record and who sees the list would change the answer, a good next question is "Who'll see this copy?"

The notes live with the project and you can read them yourself. Codex can pick up what it recorded after you connected the repository. [How this works](docs/HOW_IT_WORKS.md)

<a id="knowledge-that-compounds"></a>
<a id="reuse-a-failure-without-copying-the-old-project"></a>
<a id="carry-useful-lessons-into-the-next-project"></a>
<a id="standard-and-program"></a>
<a id="install-in-codex-from-github"></a>
<a id="standalone-codex-skill"></a>
<a id="when-you-want-more-control"></a>
<a id="chatgpt-companion"></a>

## Continue reading

- [Setup](docs/SETUP.md) covers installation, connecting and moving from the previous release.
- [Usage](docs/USAGE.md) shows how to change a requirement, review open work and bring a confirmed lesson into another project.
- [How it works](docs/HOW_IT_WORKS.md) explains which record to trust.
- [Reference](docs/REFERENCE.md) lists commands and file formats.
- [Efficiency](EFFICIENCY.md) compares time, token use and what the next chat remembered with and without Project OS.
- [Changelog](CHANGELOG.md) traces the changes from the first release.

For maintainers, see [Contributing](CONTRIBUTING.md) and [Packaging](docs/PACKAGING.md). For support and policy information, see [GitHub Issues](https://github.com/innrvoice/engineering-project-os/issues), [security](SECURITY.md), [privacy](docs/PRIVACY.md), [terms](docs/TERMS.md) and the [license](LICENSE).
