/*
 * Characters whose position differs between the macOS "French" input source and French - PC.
 * Only covers the symbols this keymap uses. Its other FR_* names from keys_fr.h are the same in both,
 * but check any new one first: FR_ASTRK, for example, is wrong on a Mac.
 *
 * SPDX-License-Identifier: MIT
 */

#pragma once

#include <dt-bindings/zmk/keys.h>

/* Number row */
#define MAC_SECT (N6)
#define MAC_EXCL (N8)
#define MAC_RPAR (MINUS)
#define MAC_MINUS (EQUAL)
#define MAC_LBRC (RA(N5))
#define MAC_LBKT (RA(LS(N5)))
#define MAC_RBRC (RA(MINUS))
#define MAC_RBKT (RA(LS(MINUS)))

/* Other keys */
#define MAC_EQUAL (FSLH)
#define MAC_PLUS (LS(FSLH))
#define MAC_PIPE (RA(LS(L)))
#define MAC_BSLH (RA(LS(DOT)))
/* Dead keys: press Space after them to get the character alone. */
#define MAC_GRAVE (BSLH)
#define MAC_TILDE (RA(N))
/* Option combinations, so they do not depend on the ANSI/ISO keyboard type. */
#define MAC_AT (RA(BSLH))
#define MAC_HASH (RA(LS(BSLH)))
/* These need macOS to treat the keyboard as ANSI. With ISO they give @ and #. */
#define MAC_LT (GRAVE)
#define MAC_GT (LS(GRAVE))
