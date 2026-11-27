# A fix was merged. Is it in the installed build?

A support colleague asks about seven ordinary UI changes in two tagged stable builds apiece. The unit of interest is the specific source change shipped in the tag. The study does not make a claim about the runtime behavior of every installation.

Each of the fourteen build questions has three evidence conditions. The first gives the issue and tag dates. The second adds the result of checking whether the original fixing commit is an ancestor of the tag. The third adds an inspection of the affected file in that tag. A reply can say that the supplied evidence leaves the answer unverified. We keep cautious replies distinct from positive claims contradicted by the actual tag.

For each change we examined the original file, the fixing commit and both immutable tagged files. The older file either matches the parent byte for byte or retains the identified old implementation. The newer file contains the changed implementation. For the disappearing minimap and filtered notebook outline, the release branch contains a separate commit with the same Git patch ID as the default-branch change. The original commit itself is absent from both of those stable tags. This provides two independent checks on the same release-support question.

The source ledger records relative paths, fixed commit IDs, file hashes, matching line numbers and ancestry results. GitHub tag dates in the desk identify source tags. They provide no independent timestamp for an end user's installation or a store rollout. [Source ledger](tag-evidence.json) · [VS Code release-branch process](https://github.com/microsoft/vscode/wiki/Release-Process)
