# Chapel X.Y.Z Release Checklist
This is the release checklist for the [X.Y.Z] release, planned to go out on
[release date].


## [Date] \(FF)
- [ ] Feature Freeze
- [ ] Update portability and package testing versions
- [ ] Assemble draft of updates to CHANGES.md and CONTRIBUTORS.md

## [Date] \(FF + 1)
- [ ] Release-over-release performance triage

## [Date] \(CF)
- [ ] Code Freeze
- [ ] Take careful stock of nightly testing status
- [ ] Complete any fixes needed for protability testing and package building
- [ ] Remove pre-release numbers from the code

## [Date] \(DF)
- [ ] Docs Freeze
- [ ] Finalize and merge updates to CHANGES.md and CONTRIBUTORS.md

## [Date] \(DF + 1)
- [ ] Create release branch and tag
- [ ] Create and validate release tarball
    - [ ] Upload tarball to tmp online location
- [ ] Build Linux packages
- [ ] Stage Homebrew update PR
- [ ] Stage Spack update PR

## [Date] \(DF + 4)
- [ ] Draft release announcement blog post and social media blurb

## [Date] \(DF + 5)
- [ ] Update version number of main branch
    - [ ] Near simultaneously with merge, push version button update to website
    - [ ] Unfreeze main

## [Date] \(DF + 6)
- [ ] Stage draft GitHub release
  - [ ] Upload Linux packages
- [ ] Stage performance graph update PR
- [ ] Finalize release announcement blog post and social media blurb
- [ ] Stage website updates

## [Date] \(RD)
- [ ] Publish GitHub release
- [ ] Publish images to DockerHub
- [ ] Merge performance graph update PR
- [ ] Update website docs for the release
- [ ] Post release announcement to blog and social media
  - [ ] Edit GitHub release text to include link to blog post

# [Dates] \(RD + 1)
- [ ] Ensure sitemap is updated
- [ ] Ensure CLBG codes are up to date
- [ ] Pat yourself on the back :)
