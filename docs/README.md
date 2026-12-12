# ChatBotAI

A Python chatbot engine. You describe conversations in simple **templates** (patterns and responses), and anything the templates don't cover is answered by a **local AI model through Ollama**. Nothing is sent to the cloud.

## Features

- Template-based conversations with regex matching, no coding needed
- Session memory (remember a user's name, counters, anything else)
- Conditions (`if` / `elif` / `else`), random responses, and matching against the bot's previous message
- Nested topics for multi-step conversations
- Python callbacks and REST API calls from inside a template
- Local AI fallback with Ollama (default model: `llama3.2:1b`)
- Terminal and desktop (Tk) chat interfaces
- Built-in languages: English, German, Portuguese (Brazil), Hebrew

## Installation

Requires Python 3.9 or newer.

```bash
pip install -r requirements.txt
pip install .
```

The template engine works without Ollama. To enable AI answers for messages no template matches, install Ollama and pull the model. See [OLLAMA_SETUP.md](OLLAMA_SETUP.md).

> `python setup.py install` also works and offers to install Ollama for you.

## Quick start

Try the built-in demo:

```python
from chatbot import demo

demo()                  # English, desktop window if Tk is available
demo(gui=False)         # force the terminal
demo(language="de")     # German
```

Use your own template:

```python
from chatbot import Chat

chat = Chat("my_bot.template")
chat.converse("Hi, how are you?", gui=False)   # interactive, type "quit" to stop

print(chat.respond("hello"))                    # or get a single reply
```

Choose another model or user session:

```python
chat = Chat("my_bot.template", ai_model="phi3:mini")
chat.respond("hello", session_id="user-42")     # each session has its own memory
```

## Writing templates

A template is a text file made of **blocks**. Each block has what the user says (`client`) and what the bot answers (`response`).

```
{% block %}
    {% client %}what is your name{% endclient %}
    {% response %}My name is ChatBot{% endresponse %}
{% endblock %}
```

Matching is case-insensitive, and the matched text reaches you in lower case.

### Using what the user said

Parentheses in the pattern capture text. Use `%1`, `%2`, ... in the response:

```
{% block %}
    {% client %}do you like (.*){% endclient %}
    {% response %}Yes, I like %1.{% endresponse %}
{% endblock %}
```

You can also name groups with `(?P<name>...)` and use them as `%name`.

### Random responses

Add several `response` tags. One is picked at random:

```
{% block %}
    {% client %}do you like (.*){% endclient %}
    {% response %}Yes, I like %1.{% endresponse %}
    {% response %}Not sure about %1.{% endresponse %}
{% endblock %}
```

### Memory

Curly braces are the session memory: `{key:value}` stores a value (and also prints it), and `{key}` reads it back.

```
{% block %}
    {% client %}my name is (.*){% endclient %}
    {% response %}Nice to meet you, %1! {name:%1}{% endresponse %}
{% endblock %}

{% block %}
    {% client %}who am i{% endclient %}
    {% response %}{% if {name} %}You are {name}.{% else %}I do not know yet.{% endif %}{% endresponse %}
{% endblock %}
```

Conditions support `==`, `!=`, `<`, `>`, `<=`, `>=` and combine with `&` (and) and `|` (or). Use `{% elif ... %}` for more branches.

### Text helpers

| Tag | Result |
| --- | --- |
| `{% up %1 %}` | UPPER CASE |
| `{% low %1 %}` | lower case |
| `{% cap %1 %}` | Capitalized |
| `{% chat some text %}` | Answer as if the user had typed that text |

### Matching the previous bot message

`prev` makes a block apply only when the bot's last message matched a pattern:

```
{% block %}
    {% client %}(I am |my name is )?(.*){% endclient %}
    {% prev %}(.*)tell me your name{% endprev %}
    {% response %}Thank you {name:%2}{% endresponse %}
{% endblock %}
```

### Topics (multi-step conversations)

A `group` holds blocks that only apply while that topic is active. Enter a topic with `{% topic name %}` and leave it with `{% topic %}`:

```
{% block %}
    {% client %}I want pizza{% endclient %}
    {% response %}Large or small?{% topic pizza %}{% endresponse %}
{% endblock %}

{% group pizza %}
    {% block %}
        {% client %}(large|small){% endclient %}
        {% response %}One %1 pizza coming up.{% topic %}{% endresponse %}
    {% endblock %}
    {% response %}Please say large or small.{% endresponse %}
{% endgroup %}
```

The `response` placed directly inside a group is the default answer when nothing in the group matches. Groups can be nested.

### Python callbacks

Register a function, then call it from a template. The function receives the `session` and the text you pass, and returns a string:

```python
from chatbot import Chat, register_call

@register_call("add")
def add(session, query):
    a, b = query.split(",")
    return str(int(a) + int(b))

chat = Chat("my_bot.template")
```

```
{% block %}
    {% client %}(?P<a>[0-9]+) plus (?P<b>[0-9]+){% endclient %}
    {% response %}{% call add: %a, %b %}{% endresponse %}
{% endblock %}
```

`@register_call` without a name uses the function's own name. Registering the same name twice raises `ValueError`.

`session.memory` is a dictionary you can read and write from Python, see [examples/get_set_memory_example.py](examples/get_set_memory_example.py).

### REST APIs

Describe the API in a JSON file (or a dict) and pass it with `api=`:

```json
{
  "weather": {
    "today": {
      "method": "GET",
      "url": "https://example.com/weather",
      "type": "JSON",
      "value_getter": ["summary"]
    }
  }
}
```

```python
chat = Chat("my_bot.template", api="api.json")
```

```
{% block %}
    {% client %}weather in (.*){% endclient %}
    {% response %}[weather:today,city:%1]{% endresponse %}
{% endblock %}
```

Square brackets call the API: `[api_name:method_name,key:value,...]`. Write the parameters with no spaces after the commas, since a space becomes part of the parameter name. `type: "JSON"` parses the reply, and `value_getter` is the path of keys to the value you want.

## AI fallback

When no template block matches, the message goes to the local Ollama model. If Ollama or its Python package is missing, the bot answers with a friendly message instead of crashing. You can pass `correct_grammar=True` to clean up the AI's replies with simple rules (off by default).

## Examples

- [examples/Example.py](examples/Example.py): a callback with a small knowledge base
- [examples/get_set_memory_example.py](examples/get_set_memory_example.py): reading and writing session memory

## Tests

```bash
python -m unittest discover -s test -p "test_*.py"
```

Tests that talk to a real model need Ollama running. The mocked tests run anywhere.

## Project layout

```
chatbot/            engine, GUI, spellchecker, language data (local/<lang>/)
examples/           runnable examples
test/               unit tests
OLLAMA_SETUP.md     Ollama installation guide
TODO.md             roadmap
```
