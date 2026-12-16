.. _best-practices-releasing-chapel:

Releasing Chapel
================

The process for creating a new Chapel release is documented in
[.github/ISSUE_TEMPLATE/90-release_checklist.md](https://github.com/chapel-lang/chapel/blob/main/.github/ISSUE_TEMPLATE/90-release_checklist.md).
This document can be used as a template for a GitHub issue for coordinating a
given release, which is the recommended approach. Text in [square brackets] is
meant to be filled in with values specific to the new release.  It can also be
directly referenced as release instructions -- make sure to read commented
lines as well, not just top-level checklist items.

The steps make reference to the following named dates, which should be decided
on when planning a new release. They are not strictly needed if there is no set
deadline or expected timeframe for the release process, but they may be a
helpful guide.

- **Feature Freeze (FF)**: The date after which no new "features" should be
  merged in to main. Typically, these are considered to encompass new
  capabilities as well as changes/enhancements to existing capabilities that
  are not bug fixes.

  *Marks the beginning of the release process.*
- **Code Freeze (CF)**: The date after which no code changes should be merged
  in to main, ideally including bugfixes. This excludes most documentation, but
  includes documentation which affects testing, such as primers and executable
  tests in the spec.

  *Typically 1 week after FF.*
- **Doc Freeze (DF)**: The date after which no documentation changes should be
  merged in to main. At this point, the source tree should not change at all
  until after the release branch is cut and release artifacts have been
  generated.

  *Typically 1 day after CF.*
- **Release Day (RD)**: The date on which the release will be done. All release
  artifacts should be made publicly available in their final forms on this
  date, to the extent possible. At minimum, the source tarball must be
  published in a new "Release" on the GitHub repo.

  *Typically 1 week after CF, and 2 weeks after FF.*
