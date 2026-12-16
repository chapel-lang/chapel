---
name: Release Checklist
about: Checklist steps and instructions to follow when making a new Chapel release.
title: '[Release Checklist]: '
---

# Chapel X.Y.Z Release Checklist
This is the release checklist for the [X.Y.Z] release, planned to go out on
[release date].


## [Date] \(FF)
- [ ] Remind developers it's Feature Freeze day
- [ ] Update portability testing and package building versions
  <details><summary>Instructions</summary>
  This step is to PR an update to the versions of the distributions that are
  tested in portability testing, and that we build packages for.

  The following places need to be updated as applicable:
  - `util/devel/test/portability/README-distro-timelines.txt`
  - `util/devel/test/portability/{apptainer,bsd-vm}/current`
  - `util/devel/test/portability/{apptainer,bsd-vm}/x_problems`
  - `util/packaging/*`
  - `doc/rst/usingchapel/prereqs-commands.rst`
    (using the script `util/devel/test/portability/apptainer/extract-docs.py` as
    enforced by CI)

  Notes about what versions to support:
  - EOL versions of distributions may be retired at will (even off release cycle
    if desired), and should be retired during this release step.
  - During this step, consider adding testing for any new distros that have
    become popular, or dropping distros that are no longer popular.
  - In general, support LTS releases until they are EOL.
  - Don't bother with providing packages for non-LTS Ubuntu releases.
  - If supporting a version gives us a lot of difficulty and we think it's
    infeasible to work around, you may decide to drop it early.
  </details>
- [ ] Assemble draft of updates to CHANGES.md and CONTRIBUTORS.md
  <details><summary>Instructions</summary>
  Brad to fill in
  </details>

## [Date] \(FF + 1)
- [ ] Release-over-release performance triage
  <details><summary>Instructions</summary>
  This task is to make a best-effort at ensuring no performance regressions (or
  even unappreciated performance improvements) have made it in during this
  release cycle.

  We have long run nightly performance testing on internal HPE resources, with
  results published at https://chapel-lang.org/perf-nightly.html . How long
  updates to these data will continue is uncertain, but at time of writing it
  is still running, and in any case historical data should remain available. The
  most important configurations to look at are:

  | Name                           | Locality | Graphs                                                                                                |
  |--------------------------------|----------|-------------------------------------------------------------------------------------------------------|
  | chapcs                         | Single   | [[Performance Tracking](https://chapel-lang.org/perf/chapcs/?suite=performancetracking)]              |
  | 16-node-apollo-hdr             | Multi    | [[Performance Tracking](https://chapel-lang.org/perf/16-node-apollo-hdr/?suite=performancetracking)]  |
  | 16-node-hpe-cray-ex            | Multi    | [[Performance Tracking](https://chapel-lang.org/perf/16-node-hpe-cray-ex/?suite=performancetracking)] |
  | arkouda.chapcs                 | Single   | [[All](https://chapel-lang.org/perf/arkouda/chapcs/?graphs=all)]                                      |
  | arkouda.16-node-hpe-apollo-hdr | Multi    | [[All](https://chapel-lang.org/perf/arkouda/16-node-hpe-apollo-hdr/?graphs=all)]                      |

  Outstanding unexpected performance gains or losses should be recorded in an
  issue. If practical, losses should be resolved before the release.
  </details>

## [Date] \(CF)
- [ ] Remind developers it's Code Freeze day
- [ ] Take careful stock of nightly testing status
  <details><summary>Instructions</summary>
  Review the latest GitHub Actions nightly testing results, which should be
  posted to the ["Nightly Testing" topic on the Chapel
  Discourse](https://chapel.discourse.group/c/notifications/nightly-testing/26).
  Ideally there should be no failures, or any failures should be
  sporadic/infrastructure issues that don't reflect issues with the code. In any
  case, resolve outstanding failures, or make the decision that they are
  acceptable to ship in the release.
  </details>
- [ ] Complete any fixes needed for portability testing and package building
  <details><summary>Instructions</summary>
  Ensure the PR from updating portability and package versions is merged, and
  that any outstanding failures it has caused are resolved.
  </details>
- [ ] Remove pre-release numbers from the code
  <details><summary>Instructions</summary>
  This step changes the sources to reflect an official release version, rather
  than being marked as pre-release.

  Set `CHPL_OFFICIAL_RELEASE` to `true` in `CMakeLists.txt`, then rebuild the
  project with `make`. This will cause the script
  `util/config/update-release-and-version-info` to make the necessary changes
  across the rest of the codebase. Exactly the following files should be
  affected:
   - `CMakeLists.txt`
   - `doc/rst/conf.py`
   - `doc/rst/language/archivedSpecs.rst`
   - `doc/rst/usingchapel/QUICKSTART.rst`
   - `doc/rst/usingchapel/chplenv.rst`
   - `man/confchpl.rst`
   - `man/confchpldoc.rst`
   - `test/compflags/bradc/printstuff/versionhelp.sh`
   - `test/chpldoc/compflags/combinations/versionhelp-chpldoc.sh`

  Once complete, the compiler and man pages should be rebuilt to verify the
  changes are working as expected. PR the changes. A reviewer should verify the
  version numbers are correct and the pre-release tags are properly removed.
  This review can also be compared to previous PRs for this work.

  Ideally, this PR should be merged right after all code changes for the freeze
  are in.
  </details>

## [Date] \(DF)
- [ ] Remind developers it's Doc Freeze day
- [ ] Finalize and merge updates to CHANGES.md and CONTRIBUTORS.md
  <details><summary>Instructions</summary>
  Brad to fill in
  </details>

## [Date] \(DF + 1)
- [ ] Create release branch and tag
  <details><summary>Instructions</summary>
  Create and push the release branch and release tag for the new release on the
  Chapel repo.

  From a clean checkout of frozen `main`, the following commands should do it,
  assuming your remote is the default `origin`, and filling in appropriate
  values in [square brackets]. For the `[short_version]`, use the short X.Y
  version format as opposed to X.Y.Z -- _unless_ the patch version component Z
  is something other than 0, in which case use X.Y.Z.
  ```sh
  git branch release/[short_version]
  git push origin release/[short_version]
  git tag -a [X.Y.Z] -m "Chapel [X.Y.Z] ([Month] [Year])"
  git push origin [X.Y.Z]
  ```

  If for any reason the release code needs to be updated (breaking freeze)
  after the branch and tag have already been made, repeat the above steps,
  adding the `-f` (force) flag to the `git tag` and `git push` of that tag to
  overwrite the previous value. (It should not be necessary to force-push the
  branch, since changes should just be added as new commits on top of the
  existing branch.)
  </details>
- [ ] Create and validate release tarball
  <details><summary>Instructions</summary>
  Create the release source tarball by running the
  [release-tarball.yml](https://github.com/chapel-lang/chapel/actions/workflows/release-tarball.yml)
  GitHub Actions workflow. Run the workflow from the release branch, and
  specify the full X.Y.Z release version. Download the resulting tarball
  artifact from the workflow run.

  Make note of its SHA256 hash for later use, either by copying the digest
  displayed by GitHub, or by running `shasum -a 256 [tarball]`.

  Perform validation of the tarball by installing Chapel from it, following the
  Quickstart instructions on the Chapel homepage
  (https://chapel-lang.org/docs/usingchapel/QUICKSTART.html). Double check
  paths and verify environment variables to confirm the version of the `chpl`
  compiler is correct. Compile the following examples and confirm they can be
  executed without errors or unexpected output:
   - `examples/hello.chpl`
   - `examples/hello3-datapar.chpl`

  This tarball may be considered and referred to as a "release candidate"
  tarball, until we actually publish it in the release and it becomes "final"
  or "official". It's possible that issues discovered late in the release
  process may require code changes and re-building the tarball.
  </details>
- [ ] Upload tarball to tmp online location
  <details><summary>Instructions</summary>
  Brad to fill in
  </details>
- [ ] Build Linux packages
  <details><summary>Instructions</summary>
  Build the release Linux packages by running the
  [release-packages.yml](https://github.com/chapel-lang/chapel/actions/workflows/release-packages.yml)
  GitHub Actions workflow. Run the workflow from the release branch. Specify
  inputs as follows:
   - `chpl_version`: Release version in X.Y.Z format.
   - `tarball_url_or_id`: If using the tarball artifact directly from GitHub
     Actions, it will not be possible for this job to download it by URL, so
     instead provide the artifact's ID -- the numeric slug at the end of its
     URL. For a tarball hosted at any other online location, just provide its
     URL.
  - `package_version`: 1, unless this is a re-spin of packages that had already
    been published for this release.

  Download all package artifacts created by this workflow run, and ensure the
  expected number of them are present.
  </details>
- [ ] Stage Homebrew update PR
  <details><summary>Instructions</summary>
  Create a _draft_ PR updating the copy of the Chapel formula in
  [homebrew-core](https://github.com/Homebrew/homebrew-core). The OP should
  also state that this is a draft, and when it is expected to be finalized
  (release day).

  This draft PR should include:
   - Updating the URL and SHA256 of the source tarball to that of the candidate
     release tarball, hosted at its temporary location.
   - Updating dependency versions to the latest we support, or unpinning them if
     they were pinned to an old version and we now support the latest.
   - Any changes we've made to our copy of the formula (in
     util/packaging/homebrew/chapel.rb) since the last release.
     Look through PRs/CHANGES.md as well as reviewing the Git history to find
     these.
   - Any necessary adjustments to changes others have made to our formula
     upstream in the homebrew-core repo since our last release. You can examine
     the history of the formula in homebrew-core to find those changes.
     Typically we just accept these changes, but we may disagree with them or
     make refinements.

  Follow Homebrew's contributor instructions on PR contents and expected local
  testing. Look at previous release PRs for reference if needed.

  Leave it as a draft until release day, then mark as "ready for review" and
  edit the OP to no longer indicate it is a draft.
  </details>
- [ ] Stage Spack update PR
  <details><summary>Instructions</summary>
  Similar to Homebrew, create a _draft_ PR updating the copy of the Chapel
  package in [spack-packages](https://github.com/spack/spack-packages). The OP
  should also state that this is a draft, and when it is expected to be
  finalized (release day).

  Generally required changes for this draft PR are:
   - Add a new `version` entry for the new release.
     - Will need to set custom URL while we using the temporary tarball URL.
   - Deprecate the oldest non-deprecated version.
     - Our policy is to keep the 2 previous release versions before the latest
       version. Spack maintainers may remove deprecated versions at will upon
       new Spack releases.
     - If we run into a situation where this causes us to deprecate all
       versions of Chapel that Arkouda can use, thus breaking the Arkouda Spack
       package, we'll need to communicate with Arkouda devs about that and
       figure it out. This is enforced by a Spack pre-merge CI pipeline which
       attempts to concretize all e4s packages together. If this happens,
       either the Arkouda spack package (and potentially Arkouda itself, if the
       dependency range is correct) will need to be updated, or the Chapel
       version will need to be left un-deprecated. Generally as long as the
       Arkouda package is up to date and has accurately expressed dependencies,
       it's unlikely our deprecation policy will leave them stranded.
   - Close off the version constraint on any patches from previous versions
     that are not required in the new release. Generally we want as few patches
     as possible, to keep the Spack package close to upstream.
   - Add any required patches for the new release. Patches can either be
     GitHub-generated PR patches linked to externally, or patch files included
     alongside the package; the former is preferred. See existing patches used
     in the package for examples of each.
   - Update the LLVM version dependency section to cover the new release. If
     LLVM supported versions are unchanged from the previous release, extend
     the `depends_on` entry from the previous release to include this one. If
     it's changed, add a new entry for the latest version, and close off the
     version constraint of the previous entry.
       - Update CUDA and ROCm supported versions to match any changes in
         https://chapel-lang.org/docs/technotes/gpu.html#requirements .
   - Any other changes required to make the Spack package work or add new
     features. In particular, if we've made any changes to chplenv variables,
     these may need to be reflected in the Spack package's variants.
   - Add yourself to the package's maintainers list if you would like to be
     notified of future changes and aren't already on it. (Can be done in a
     separate PR.)

  Due to [Spack's CI
  process](https://github.com/spack/spack-infrastructure/blob/main/docs/deferred_pipelines.md)
  which requires a pipeline to catch up to the commit on `develop` that your PR
  is based off of, it can take quite a while (on the order of days) for testing
  to run. Make sure you do not merge or rebase the PR unless actually
  necessary, since that restarts the clock.

  Look at previous release PRs for reference if needed.

  Leave it as a draft until release day, then edit the OP to no longer indicate
  it is a draft.

  (TODO: fill this in in more detail)
  Then, perform testing of the updated Spack package. Test the new latest
  version using a variety of package variants, including across different GPU
  hardware if possible.
  </details>

## [Date] \(DF + 4)
- [ ] Draft release announcement blog post and social media blurb
  <details><summary>Instructions</summary>
  Start drafting the release announcement blog post, on a PR to
  [chapel-blog](https://github.com/chapel-lang/chapel-blog). See previous
  release announcements for examples. Title this so it ends up matching the
  https://chapel-lang.org/blog/posts/announcing-chapel-[X.Y]/ URL format we
  assume. We rely on this so we can write links to the blog post from
  elsewhere, before it is actually published.

  Additionally, write up a short blurb announcing the release, to be used in
  posts across all our social media channels. This should be brief to fit
  typical social media post length (and attention span), a few hundred
  characters, and always link readers to the blog post for more details.
  </details>

## [Date] \(DF + 5)
- [ ] Update version number of main branch
  <details><summary>Instructions</summary>
  Update the version numbers in the code, from an official release at the
  version of the release in progress, to a pre-release state for the next
  release.

  Update the following values in `CMakeLists.txt`:
   - `CHPL_*_VERSION`: to next version number
   - `CHPL_PREV_*_VERSION`: to just-released version number
   - `CHPL_OFFICIAL_RELEASE`: to `false`

  Then, rebuild the project with `make`, and the script
  `util/config/update-release-and-version-info` should update the remaining
  files. The modified files should be:
   - `CMakeLists.txt`
   - `doc/rst/conf.py`
   - `man/confchpl.rst`
   - `man/confchpldoc.rst`
   - `test/compflags/bradc/printstuff/version.goodstart`
   - `test/compflags/bradc/printstuff/versionhelp.sh`
   - `test/chpldoc/compflags/combinations/versionhelp-chpldoc.sh`

  PR this change. Using previous PRs as an example, a reviewer should ensure
  that:
   - the new release number is properly reflected
   - 'pre-release' is uncommented
   - the PR message includes the reference to the PR that was used to remove
     the pre-release tags, earlier in the release process

  Wait until ready to make the version button update simultaneously, then merge
  this PR.
  </details>
- [ ] Near simultaneously with merge, push version button update to website
  <details><summary>Instructions</summary>
  Brad to fill in
  </details>
- [ ] Unfreeze main
  <details><summary>Instructions</summary>
  Once the version data is updated to reflect the next pre-release, `main`
  can be considered unfrozen, and PRs can start being merged again. The
  only task to do here is let other developers know.
  </details>

## [Date] \(DF + 6)
- [ ] Stage draft GitHub release
  <details><summary>Instructions</summary>
  From the [GitHub Releases
  page](https://github.com/chapel-lang/chapel/releases), click "Draft a new
  release", then:
    - Select the tag corresponding to the new release
    - Title it like "Chapel [X.Y.Z] Release ([Season] [Year])"
    - Fill in the release notes (description) field. Use the previous release's
      text as a template, with the exception of removing the release
      announcment blog post link; this is added in a later step once the blog
      post is published, to break a circular dependency in links between these
      two.
      - This is a good time to make any other updates to the description as
        appropriate/desired.
    - Upload ("attach") the tarball to the release.
    - Hit the "Save draft" button.
  </details>
  - [ ] Upload Linux packages
    <details><summary>Instructions</summary>
    Upload ("attach") the Linux packages (downloaded from workflow artifacts
    after being built earlier) to the draft release. This may take a while
    depending on your internet connection speed. Then hit "Save draft", reload
    the page, and ensure all the packages you uploaded actually made it on
    there.
    </details>
- [ ] Stage performance graph update PR
  <details><summary>Instructions</summary>
  The Chapel repository has graphs that illustrate performance by release and
  the first PR is to help timestamp the current release. There are two files
  that need to be modified to include the new release date and version data:
   - `util/pastPerformance/testReleasesPerformance`
     - Add an entry for the new release, using its _branch_ date for
       `CHPL_TEST_PERF_DATE`.
   - `util/test/perf/perfgraph.js`
     - Add an entry for the new release, using the correct branch date and
       expected release date.

  The changes are minor and can be viewed post commit, but testing is always
  good. One mechanism to verify the changes is to run the following, then take
  a look at `localhost:8000` in your browser:
  ```sh
  cd $CHPL_HOME
  start_test --performance --startdate 03/01/22 test/studies/jacobi/
  cd test/perfdat/$(hostname)/html/
  python3 -m http.server 8000
  ```

  Ensure there are no errors, and that the performance graphs render a vertical
  line corresponding to the branch date of the release.
  </details>
- [ ] Stage website updates
  <details><summary>Instructions</summary>
  Brad to fill in
  </details>

## [Date] \(RD)
- [ ] Publish GitHub release
  <details><summary>Instructions</summary>
  After this step, the new release is essentially considered "released". Hold
  off until you're comfortable with the finalized state of release artifacts,
  and ready to complete the subsequent steps in relatively quick succession (to
  the extent practical).

  Navigate to the draft GitHub Release created for this release. Ensure exactly
  the latest copies of the binaries and tarball are attached, if any rebuilding
  had to be done. Finally, hit the big "Publish release" button.
  </details>
- [ ] Publish images to DockerHub
  <details><summary>Instructions</summary>
  Run the
  [release-docker.yml](https://github.com/chapel-lang/chapel/actions/workflows/release-docker.yml)
  GitHub Actions workflow. Run the workflow from the release branch, and
  specify the X.Y.Z release version.

  This workflow only re-tags an existing image with the release version. It
  assumes there is already a published image built from (and tagged with) the
  SHA of the release branch, which should have occurred in a nightly run. If
  that did not occur for any reason, it may be necessary to manually trigger a
  Docker build (possibly via a full run of nightly checks) at that SHA first.

  Once the release workflow completes, update the description of the base
  Chapel image on DockerHub, visible at https://hub.docker.com/r/chapel/chapel
  . It should only be necessary to update the latest version mentioned in the
  description text, to the just-released version. This is also a good time to
  make other (release-independent) changes to the description, if desired.
  </details>
- [ ] Merge performance graph update PR
  <details><summary>Instructions</summary>
  Check that the dates used in it are still correct, then merge the perf graph
  update PR you prepared earlier.
  </details>
- [ ] Update website docs for the release
  <details><summary>Instructions</summary>
  Brad to fill in
  </details>
- [ ] Post release announcement to blog and social media
  <details><summary>Instructions</summary>
  Merge the PR adding the release announcement post to the blog, and post the
  release blurb to all social media channels we have.
  </details>
  - [ ] Edit GitHub release text to include link to blog post
    <details><summary>Instructions</summary>
    Edit the placeholder spot in the GitHub release's text to link to the
    published release announcement blog post. (This spot may just be the plain
    text "release announcement", which can be made into a clickable link.)

    This is done as its own step because the release announcement blog post and
    the GitHub release mutually link to each other, so the links have to be
    made one at a time to avoid publishing a (temporarily) broken link.
    </details>

# [Dates] \(RD + 1)
- [ ] Ensure sitemap is updated
  <details><summary>Instructions</summary>
  Brad to fill in
  </details>
- [ ] Ensure CLBG codes are up to date
  <details><summary>Instructions</summary>
  Brad to fill in
  </details>
- [ ] Pat yourself on the back :)
  <details><summary>Instructions</summary>
  Congratulations on the successful release!
  </details>
