Feature: app

  The app in app/: it answers every request with the request itself. Replace
  it with your own model, registering each capability here first.

  @APP-01 @build
  Scenario: The app answers every request with the request itself
    Given the model in app/src/App.lex.tex
    When prism-code check has Lean's kernel prove App.answers_with_the_request
    Then the answer to every request is that request, byte for byte
    And prism-code build replays the request hello, answered hello

  @ATL-01 @build
  Scenario: The Atlas block is 24 distinct D4 roots, every one of the 384 signed coordinate permutations keeps it, and the Atlas parameter chain reaches 12288 by arithmetic alone
    Given the model in app/src/Atlas.lex.tex
    When prism-code check has Lean's kernel prove the five t1 theorems
    Then the block has 24 distinct roots and 384 signed permutations keep it

  @ATL-02 @build
  Scenario: Projection can fail: the Atlas space projects onto model A through a signed permutation, and a null space of the same size does not
    Given the model in app/src/Atlas.lex.tex
    When prism-code check has Lean's kernel prove the two t2 theorems
    Then the Atlas space is accepted and the null space is refused

  @ATL-03 @build
  Scenario: A content address names points and is not itself a projection: addressing the model alone is refused, and addressing space and model alike is accepted
    Given the model in app/src/Atlas.lex.tex
    When prism-code check has Lean's kernel prove the four t3 theorems
    Then addressing the model alone is refused and addressing both sides is accepted

  @ATL-04 @build
  Scenario: For the fixed integer models, one named map reproduces every output of model A and no map in the class reaches model B
    Given the model in app/src/Atlas.lex.tex
    When prism-code check has Lean's kernel prove the two t4 theorems
    Then model A is reproduced and model B is out of reach

  @ATL-05 @build
  Scenario: The 120 root classes of E8 and the Atlas instance are built here: 120 distinct roots with 56 neighbours each, and an instance of 48 classes in four D4 blocks of 12 that is tight, 20 neighbours inside and 24 outside
    Given the model in app/src/E8.lex.tex
    When prism-code check has Lean's kernel prove the six E8 theorems
    Then the 48-class Atlas instance is built and tight

  @ATL-06 @build
  Scenario: The verdict rules are fixed before any result: a passing pair beats ten times its control, a failed gate leaves the tests uninterpreted, E2 support needs a cluster peak at 48 or 96, a refuted E2 refutes the Atlas claim, and the claim cannot be supported while E3 is untestable
    Given the model in app/src/Verdict.lex.tex
    When prism-code check has Lean's kernel prove the six verdict theorems
    Then every verdict of the experiment is computed by these rules

  @ATL-07 @build
  Scenario: The 96-vertex Atlas maps onto the 48-class E8 instance: the map is injective, sends every one of the 256 edges to inner product minus one and the mirror to the negative root, its image is exactly the 96 roots of the instance, and it is not an induced embedding
    Given the model in app/src/Bridge.lex.tex
    When prism-code check has Lean's kernel prove the seven bridge theorems
    Then the two Atlas objects are joined by one checked map

  @ATL-08 @build
  Scenario: The 96 byte classes of the Atlas specification are identified with the 96 label vertices so that the three transforms act as symmetries of the graph, with orders four, eight and two; and the context rotation commutes with the mirror on no class
    Given the model in app/src/Classes.lex.tex
    When prism-code check has Lean's kernel prove the six class theorems
    Then the byte classes and the label graph are one object with three symmetries

  @ATL-09 @build
  Scenario: One identification and one map onto the 48-class E8 instance under which every edge goes to inner product minus one, the scope and context rotations preserve every inner product, negation is the half-turn of the context, and the modality reflection does not preserve inner products
    Given the model in app/src/Equivariant.lex.tex
    When prism-code check has Lean's kernel prove its 9 theorems
    Then the two rotations are symmetries of E8 and the conflict is resolved

  @ATL-10 @build
  Scenario: The belt address is a lossless coordinate for exactly 12288 cells, the class of a byte loses information, and one cell holds fewer than 14 bits
    Given the model in app/src/Limits.lex.tex
    When prism-code check has Lean's kernel prove its 5 theorems
    Then the limits of the belt as an encoder are stated and proved

  @ATL-11 @build
  Scenario: The sealed verdict rules behave sensibly for every possible input: more transfer, a weaker control or a lower ceiling never fails a passing pair, a pair with no transfer never passes, the gate needs two thirds of the pairs, and a failed gate leaves every test uninterpreted
    Given the model in app/src/VerdictProperties.lex.tex
    When prism-code check has Lean's kernel prove its 9 theorems
    Then the rules cannot reward a worse result or punish a better one

  @ATL-12 @build
  Scenario: Applied to the recorded counts of the run of 2026-11-28, the sealed rules give: no directed pair passes, the replication gate is closed, and E2, E4 and the Atlas-specific claim are left uninterpreted
    Given the model in app/src/Results.lex.tex, which holds only raw counts
    When prism-code check has Lean's kernel compute the rates and apply the sealed rules
    Then the verdict is the kernel's and the counts are measured, not proved

  @ATL-13 @build
  Scenario: What the object forces: every cell sees the same inner products (1, 20, 54, 20, 1), the vectors form a tight frame, four generators are symmetries and reach every cell, six systems of blocks are preserved and the blocks of 24 are the four scopes, while the three levels and the 256-edge graph are not preserved
    Given the model in app/src/Census.lex.tex
    When prism-code check has Lean's kernel prove its 15 theorems
    Then the forced structure of the object is separated from what was chosen

  @ATL-14 @build
  Scenario: A decoy with the census and tight frame of the Atlas exists and is not the Atlas; seen from one cell there are eleven kinds of pairs; a layer weighted by kind commutes with all four generators and one that reads the level does not; nearest-cell coding sends every cell to itself
    Given the model in app/src/Applied.lex.tex
    When prism-code check has Lean's kernel prove its 9 theorems
    Then the hypotheses about models have a null, a symmetry class and a coding map to stand on

  @ATL-15 @build
  Scenario: The rules for the code test are fixed before any measurement: a model counts only if its own keys transfer, the Atlas code must beat the decoy, a turned copy, a random code and a fitted code by five points each, support needs two models, and refutation needs every counted model to show no advantage over the decoy and the turned copy
    Given the model in app/src/CodeRules.lex.tex
    When prism-code check has Lean's kernel prove its 7 theorems
    Then the verdict on the code hypothesis is fixed before the run

  @ATL-16 @build
  Scenario: A first set of exact integer operations: rounding a shift is within half a step with ties to even, the integer square root is exact, and hard selection among cells commutes with all four generators
    Given the model in app/src/ExactOps.lex.tex
    When prism-code check has Lean's kernel prove its 6 theorems
    Then the integer engine has a proved reference for its first operations

  @ATL-17 @build
  Scenario: The integer stages of the engine are defined here and the engine is pinned to them: on recorded inputs the Python engine and these definitions give the same integers for rounding, division, square root, the exponential, the hyperbolic tangent and the activation
    Given the model in app/src/Stages.lex.tex
    When prism-code check has Lean's kernel recompute the recorded values
    Then a difference between the engine and the definitions fails the check

  @ATL-18 @build
  Scenario: Applied to the recorded counts of round 2 of the code test on the integer engine, the sealed rules give: the gate is open in both models, the Atlas code is not ahead of the decoy or the turned copy in either, and the code hypothesis is refuted
    Given the model in app/src/CodeResults.lex.tex, which holds only raw counts
    When prism-code check has Lean's kernel apply the sealed rules
    Then the verdict is the kernel's and the counts are measured, not proved

  @ATL-19 @build
  Scenario: The rules for the configuration and block questions are total and fair: fewer nulls ahead never lose a place, a score cannot be both above and ordinary, with no nulls nothing is above, and the symmetry test runs only if the configuration is supported
    Given the model in app/src/StructureRules.lex.tex, which holds the rules sealed before measuring
    When prism-code check has Lean's kernel prove every theorem named for this claim
    Then each statement holds for the 96 cells exactly

  @ATL-20 @build
  Scenario: With the 96 cells as anchors, a description by inner products is unchanged by the four generators and loses nothing: every cell is recovered exactly from its 96 inner products
    Given the model in app/src/Anchors.lex.tex, which states the recovery identity in stored coordinates
    When prism-code check has Lean's kernel prove every theorem named for this claim
    Then each statement holds for the 96 cells exactly

  @ATL-21 @build
  Scenario: Applied to the recorded counts of the configuration and block tests on two models, the sealed rules give: the configuration question is inconclusive, the block question is refuted, and the symmetry test does not run
    Given the model in app/src/StructureResults.lex.tex, which holds only raw counts
    When prism-code check has Lean's kernel apply the sealed rules
    Then the verdicts are the kernel's and the counts are measured, not proved

  @ATL-22 @build
  Scenario: Compatibility above a bar is not an equivalence: two steps at 90 percent each pass a bar of 85 and their chain, at 81, does not; exact agreement always chains
    Given the model in app/src/Relations.lex.tex, with scores in whole percent
    When prism-code check has Lean's kernel prove both theorems
    Then measured compatibility is recorded as a measurement and never as an equivalence

  @ATL-23 @build
  Scenario: Applied to the counts of the controlled signalling test, the sealed rules give: the claim that the Atlas's table is learned and transferred better than the decoy's is refuted in the first run and again in the replication on fresh seeds
    Given the model in app/src/PodResults.lex.tex, which holds only raw counts
    When prism-code check has Lean's kernel apply the sealed rules
    Then the verdicts are the kernel's and the counts are measured, not proved

  @ATL-24 @build
  Scenario: Applied to the counts of the configuration replication on three new models, the sealed rules give refuted: in every model, tables as symmetric as the Atlas's that are not the Atlas fit the states as well; the same holds for the two earlier models
    Given the model in app/src/ConfigReplication.lex.tex, which holds only raw counts
    When prism-code check has Lean's kernel apply the sealed rules
    Then the verdict is the kernel's and the counts are measured, not proved
