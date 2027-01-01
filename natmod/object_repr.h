// SPDX-FileCopyrightText: 2026 Brad Barnett
//
// SPDX-License-Identifier: MIT

#ifndef NATMOD_OBJECT_REPR_H
#define NATMOD_OBJECT_REPR_H

#if !defined(MICROPY_OBJ_REPR) || !defined(MICROPY_OBJ_REPR_A) || !defined(MICROPY_OBJ_REPR_B) || !defined(MICROPY_OBJ_REPR_C) || !defined(MICROPY_OBJ_REPR_D)
#error "MicroPython object representation is unavailable"
#endif
#if ((MICROPY_OBJ_REPR == MICROPY_OBJ_REPR_A) + (MICROPY_OBJ_REPR == MICROPY_OBJ_REPR_B) + (MICROPY_OBJ_REPR == MICROPY_OBJ_REPR_C) + (MICROPY_OBJ_REPR == MICROPY_OBJ_REPR_D)) != 1
#error "MicroPython object representation is invalid or ambiguous"
#endif
#if MICROPY_OBJ_REPR == MICROPY_OBJ_REPR_A
#define NATMOD_OBJECT_REPR_NAME "A"
enum { NATMOD_OBJECT_REPR_A };
#elif MICROPY_OBJ_REPR == MICROPY_OBJ_REPR_B
#define NATMOD_OBJECT_REPR_NAME "B"
enum { NATMOD_OBJECT_REPR_B };
#elif MICROPY_OBJ_REPR == MICROPY_OBJ_REPR_C
#define NATMOD_OBJECT_REPR_NAME "C"
enum { NATMOD_OBJECT_REPR_C };
#else
#define NATMOD_OBJECT_REPR_NAME "D"
enum { NATMOD_OBJECT_REPR_D };
#endif

// C compilation rejects undefined identifiers that #if would treat as zero.
typedef char natmod_object_repr_valid[
    ((MICROPY_OBJ_REPR == MICROPY_OBJ_REPR_A) +
     (MICROPY_OBJ_REPR == MICROPY_OBJ_REPR_B) +
     (MICROPY_OBJ_REPR == MICROPY_OBJ_REPR_C) +
     (MICROPY_OBJ_REPR == MICROPY_OBJ_REPR_D)) == 1 ? 1 : -1];

#endif // NATMOD_OBJECT_REPR_H
