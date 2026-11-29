# Privacy

Canvas ships default settings in `config/defaults.toml` and reads personal overrides from `~/.config/canvas/config.toml`. Task artifacts go to the configured local output directory. Do not put credentials in configuration, artifacts, or evaluation fixtures.

Canvas is a set of instructions, not a network or sandbox boundary. Agent hosts, selected models, tools, plugins and evaluation providers may transmit or retain prompts, code, logs or other data according to their own settings and policies. Check those settings before use and obtain the required authorization before sending data to additional services.
