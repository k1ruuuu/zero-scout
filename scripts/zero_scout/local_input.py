from pathlib import Path

import yaml
from yaml.nodes import MappingNode

MAX_INPUT_BYTES = 2 * 1024 * 1024


class StrictLoader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        if self.check_event(yaml.AliasEvent):
            raise ValueError('YAML aliases are unsupported')
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        if isinstance(node, MappingNode):
            keys = set()
            for key_node, _ in node.value:
                key = self.construct_object(key_node, deep=deep)
                if not isinstance(key, str) or key in keys:
                    raise ValueError(f"YAML keys must be unique strings (line {key_node.start_mark.line + 1})")
                keys.add(key)
        return super().construct_mapping(node, deep=deep)


def read_local_yaml(path: str | Path):
    with Path(path).open('rb') as handle:
        content = handle.read(MAX_INPUT_BYTES + 1)
    if len(content) > MAX_INPUT_BYTES:
        raise ValueError('YAML input exceeds 2 MiB')
    return yaml.load(content.decode('utf-8'), Loader=StrictLoader)
