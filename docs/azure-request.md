# The Azure request
<!-- agent-hint
covers: the HTTP request, the language selection, the response and the errors
source: ovos_stt_plugin_azure/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: python.md
-->

This page tells you what the plugin sends to Azure and what it gives back.
The plugin sends one HTTP request for each call of `execute`.
It does not stream audio.

## What the plugin sends

The request is a `POST` to this address, where `{region}` is the `region` key:

```text
https://{region}.stt.speech.microsoft.com/speech/recognition/conversation/cognitiveservices/v1
```

| Part | Name | Value |
|---|---|---|
| Header | `Content-type` | `audio/wav;codec="audio/pcm";` |
| Header | `Ocp-Apim-Subscription-Key` | the `key` key |
| Query | `language` | the selected language |
| Query | `profanity` | the `profanity` key |
| Body | none | the audio as WAV data |

The body holds all the audio that the call gets.
The plugin does not change the sample rate or the sample width of the audio.

The audio leaves the device and goes to Microsoft.

## How the language is selected

The plugin takes the first value that exists:

1. The `language` argument of `execute`. The plugin sends it without a change.
2. The `lang` key of the configuration.
3. The language of the OpenVoiceOS session.

The plugin manager puts a value from step 2 or step 3 in BCP-47 form.

`transcribe` gives its `lang` argument to `execute`.
The value `auto` is an exception.
For `auto`, `transcribe` first runs the language detector that `bind` attaches to the plugin.
The plugin then sends the detected language.
If there is no detector, or the detection fails, the plugin uses step 2 or step 3.

The OpenVoiceOS listener gives a language with each call, so step 1 applies there.

The plugin holds no list of languages: `available_languages` returns an empty set.
Azure decides whether it accepts a language.

## What the plugin returns

The plugin reads the JSON response and returns its `DisplayText` field.

## Errors

The plugin does not check the HTTP status, and the request has no timeout.
`execute` raises an error in these cases:

- The request fails.
- The response is not JSON.
- The response has no `DisplayText` field.

For speech from the microphone, the OpenVoiceOS listener logs the error.
It then tries the plugin that `stt.fallback_module` names, when that key is set.

---
[Home](index.md) · [Next →](python.md)
