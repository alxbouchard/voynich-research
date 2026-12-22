# Before opening scores

The [examples](examples.csv) use book 3000 of the development seed range. It falls outside the 0–199 and 0–999 runs. Each example shows one line from each page of the first pair. The target is +1 for the first page and −1 for the second. The twin labels mark opaque IDs. Their lengths are those of the original hidden tokens, not the lengths of the strings used to print the identifiers. The 13 [archive hashes](archives.json) identify original HTML bundles. Their content is not distributed here. See [the design](../DESIGN.md) for the separation of books, images, labels and settings.

The executable has no file reader for the manuscript. Running its verification mode generates synthetic fixtures only, using indices 2500 and 3500 outside both score banks. The two data banks share the same generators. The independently written Python computation uses the same generated records and a different similarity calculation. Both implementations are by the same agent.
