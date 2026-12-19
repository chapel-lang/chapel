.. default-domain:: chpl

.. _readme-editions:

========
Editions
========

Chapel uses *editions* to enable continued language evolution while preserving
compatibility for existing programs.

An edition is a named version of the language.  It is selected with the
``--edition`` compilation flag.  When ``--edition`` is not specified, the
default edition is used.


Current Editions
----------------

The following table lists the currently maintained editions:

+-----------------+------------------------------------------------------------+
| Edition Name    | Description                                                |
+=================+============================================================+
| ``2.0``         | The language as it stood with the 2.0 release.  Currently  |
|                 | the default edition.                                       |
+-----------------+------------------------------------------------------------+
| ``default``     | The default edition.  Currently the same as the ``2.0``    |
|                 | edition, but may change over time.                         |
|                 |                                                            |
|                 | See :ref:`default-edition`.                                |
+-----------------+------------------------------------------------------------+
| ``preview``     | A collection of changes intended for future editions.      |
|                 |                                                            |
|                 | See :ref:`preview-edition` and :ref:`preview-changes`.     |
+-----------------+------------------------------------------------------------+


.. _default-edition:

The Default Edition
-------------------

``2.0`` is the default edition.

When no ``--edition`` flag is used at compilation, the default edition will be
relied upon.  It can also be specified via ``--edition=default``, or by
explicitly listing the default edition's unique name (e.g., ``--edition=2.0``).

Relying upon ``--edition=default`` or leaving the edition unspecified can be
beneficial.  Users should note, however, that when the default edition changes,
this will result in behavior changes across releases.

The default edition will not change frequently.  No future edition will
immediately become the default upon its creation.  There will always be at least
one release cycle between an edition's creation and becoming the default
edition, if not more.

.. note::

   We anticipate adding a compilation flag to aid in transitioning between
   editions.  The design on that flag has not been finalized, but any ideas
   along those lines are welcome, see
   https://github.com/chapel-lang/chapel/issues/27336 for the most recent
   discussion on that subject.


.. _preview-edition:

The Preview Edition
-------------------

The ``preview`` edition is a gathering point for breaking changes until there is
a sufficient quantity of them to justify a new edition.  There will always be a
``preview`` edition, though users should avoid relying on it for production code
as breaking changes will be introduced to it without warning.

Changes that have been elevated from the ``preview`` edition into an official
edition will still be present in the ``preview`` edition going forward, until
such time as a conflicting change is made.

Old Editions
------------

Editions that are no longer the default will eventually stop being supported.
However, no edition will be dropped immediately upon being replaced by another
default edition, there will always be at least one release cycle between an
edition being considered old and that edition having its support removed.

.. TODO: list old editions and their final release here, in a chart

.. _edition-changes:

What Kinds of Changes Are Subject to Editions?
----------------------------------------------

Editions define the state of the language at a point in time.  Code that uses
only stable features of a given edition should continue to work the same way
across compiler releases that support that edition (barring bugs).  Breaking
changes to stable features are made in a new edition rather than changing the
behavior of an existing one.

A feature is considered stable if it is not marked unstable (either directly or
indirectly by being included in a module that is marked unstable).

**Breaking changes** (subject to the editions process):

  * altering the behavior of a stable feature

  * removal of a stable feature

**Non-breaking changes** (generally not subject to the editions process):

  * altering the behavior of an unstable feature

  * deprecation or removal of an unstable feature

  * addition of a new feature

.. note::

   On a case by case basis, some changes that would normally be considered
   non-breaking may be treated as breaking changes. For example, if an
   unstable feature is widely used in practice, changing its behavior may be
   considered a breaking change.

The following scenarios illustrate how these categories apply in practice:

* **Changing the behavior of a stable feature** (*breaking change*):

  A stable feature's behavior only changes in the ``preview`` edition (and in a
  future edition created from it).  The ``preview`` edition collects such
  changes until a new edition is created.

* **Removal of a stable feature** (*breaking change*):

  A stable feature is only removed in the ``preview`` edition (or a future
  edition).  A feature may be deprecated in an earlier edition before it is
  removed.

* **Changing the behavior of an unstable feature** (*non-breaking change*):

  Unstable features are not considered part of an edition, so their behavior
  may change at any time.  Compiler releases should warn users when the
  behavior of an unstable feature changes.

* **Deprecation or removal of an unstable feature** (*non-breaking change*):

  Unstable features are not considered part of an edition, so they may be
  deprecated or removed at any time.  Compiler releases should warn users when
  an unstable feature is deprecated or removed.

* **Addition of a new feature** (*non-breaking change*):

  New features may be added as unstable features without being associated with
  an edition.  When a feature is ready to be stabilized, it can be added to the
  ``preview`` edition and will become stable in the next edition created from
  ``preview``.

For contributor-facing guidance on how to classify and implement these changes,
see :ref:`best-practices-editions`.

Changes
-------

This section is intended as a living list of breaking changes and which edition
they were introduced in.

.. _preview-changes:

Changes in the Preview Edition
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~


The following are a list of breaking changes currently accessible by compiling
with ``--edition=preview``.  When a new edition is created, some of these
changes may be included in that edition as well, while others may continue to
remain in the preview until they are deemed sufficiently complete.

- The ``reshape`` function has been modified to support aliasing.  This enables
  viewing an existing array's elements using a different shape for the array.
  This behavior is potentially breaking for ``ref = reshape(A, D);`` cases.
  The behavior when storing into a ``var`` or ``const`` is unchanged.

  Other changes to this function include:

  - the ability to reshape to a 1D inferred-size array (like
    ``reshape(A, 1..)``)
  - the ability to specify the shape using a series of ranges rather than a
    domain (e.g., ``reshape(A, 1..n, 1..n)``)
  - the (default-on) check to make sure dimensions donâ€™t get split or combined
    in surprising (potentially buggy) ways

  See the note on :chpl:proc:`~ChapelArray.reshape` for more information.

- The ``domain.sorted`` iterator method has been removed. It was only
  implemented for associative domains (as that was the only type of domain that
  could be sorted) and all other ``sort`` / ``sorted`` methods have been
  removed. The intended replacement is to import ``Sort`` and call
  :chpl:proc:`Sort.sorted(domain)<Sort.sorted>`.

  The temporary config ``noSortedWarnings`` has also been removed, as its only
  purpose was to suppress warnings about the ``domain.sorted`` method.

- Casts and printing of complex numbers involving ``nan`` have been adjusted to
  reflect the values of individual components instead of making the entire value
  be ``nan``.

- Return type inference attempts to compute a common parent class type when
  all branches return a class. This way, two sibling classes ``Child1`` and
  ``Child2`` can be returned from two different branches, and the return type
  will be inferred as their parent class ``Parent`` instead of producing
  an error. See the note in the :ref:`Implicit_Return_Types` section for
  more details.

- The ``string.contains()`` and ``bytes.contains()`` methods return whether
  a given pattern is found within the receiver string or bytes value.

- The ``list.find()`` and ``list.contains()`` methods can optionally accept a
  predicate callable, allowing users to search for elements matching a custom
  condition rather than only equality comparison.

- The ``FileSystem.listDir()``, ``FileSystem.findFiles()``,
  and ``FileSystem.walkDirs()`` iterators throw when they encounter an error,
  rather than just printing the error to stdout.

- Exponentiation operator overloads (``**``) are supported for ``param
  real/imag/complex`` values taken to ``param real/imag/complex`` or
  ``param integral`` exponents and considered stable.

- The `Math` module defines a new ``lcm()`` procedure that supports
  computing least common multiples of integral values.

- Default comparison operators on records (``==``, ``!=``, ``<``,
  ``<=``, ``>``, ``>=``) are defined as module code accepting two
  generic arguments of type ``record`` rather than being inserted by
  the compiler.  These defaults only support comparing two records of
  matching type.  This change should not result in behavior changes
  for most programs, unless a record type's only comparison operators
  are defined using tertiary methods.  In such cases, a default
  comparison operator will now be available in scopes that do not have
  access to the tertiary method.

- The ``isFinite()``, ``isInf()``, and ``isNan()`` functions are now defined
  for ``imag`` values, in addition to ``real`` values.

- The ``Error.stacktrace()`` method has been added to inspect the stack trace
  of a thrown error.
