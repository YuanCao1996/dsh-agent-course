# Hello DSH badge

A minimal Client plugin example for the DSH Agent Course.

## What it does

Adds a small blue `Hello DSH` badge under the conversation composer.

## How to install

1. Open DSH **Plugins**.
2. Choose **Add plugin**.
3. Select this directory (`examples/dsh-hello-plugin`).
4. Enable **Hello DSH badge**.
5. Open a new conversation and look under the composer.

## Limitations

- The slot name `conversation.composer.dock` is from the official DSH decoration template.
- If your DSH version does not expose this slot, installation may succeed but the badge will not render. Check the plugin diagnostics instead of assuming it is installed correctly.
- This example only renders UI; it does not call tools or change Agent behavior.
