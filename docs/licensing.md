# Licensing and provenance

This repository contains work from several sources. There is currently **no confirmed repository-wide license**. Both the old README and the upstream README claim MIT, but the linked license file is missing; the scope and attribution for the different components need clarification.

| Material | Provenance and available terms |
| --- | --- |
| Case top and bottom, including the print files and CAD inputs | Derived from [AlexNly's case](https://github.com/AlexNly/zmk-config-sofle/tree/main/case). The three unchanged upstream 3MFs are in [`case/upstream`](../case/upstream). [AlexNly's README](https://github.com/AlexNly/zmk-config-sofle/blob/main/README.md) claims MIT, but its linked `LICENSE` file is absent. Confirm the applicable terms, scope, and attribution with the rights holder. |
| Sofle/PandaKB PCB mechanical plan | The copied STEP is accompanied by its [upstream MIT notices](../case/sources/pcb/UPSTREAM-NOTICE.txt), which must remain with it. These notices do not license the other case files. |
| Firmware configuration | [`sofle.keymap`](../config/sofle.keymap) and [`sofle.conf`](../config/sofle.conf) retain their original MIT SPDX and copyright headers. Check the provenance and terms of other firmware dependencies separately; they are not all covered by those headers. |
| French key aliases | [`keys_fr.h`](../config/keys_fr.h) is generated from Unicode CLDR data by [zmk-locale-generator](https://github.com/joelspadin/zmk-locale-generator) v1.5.0. Its header retains the Unicode copyright and license notice; keep it with the file. |
| Project-specific documentation and scripts | No separate license has been selected or confirmed for the user's contributions. |

Before publishing or choosing a repository-wide license, confirm the applicable rights and obtain any required permission for the upstream case and derivatives. A license chosen for original contributions cannot override third-party terms.
