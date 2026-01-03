# ADR-001: ROS 2 Distro Selection (Ubuntu 22.04 + Humble)

**Status**: Accepted
**Date**: 2026-01-03
**Review Date**: 2026-04-03

---

## Context

Module 1 targets learners on Ubuntu 22.04 LTS (stable, widely deployed). ROS 2 offers multiple active distros (Humble, Iron, Jazzy), each with different:
- Package availability and stability guarantees
- DDS implementation and QoS profile support
- Long-term support timelines (Humble: until May 2027; Iron: until April 2026)
- Tutorial ecosystem and community resources

The specification mandates version pinning (Constitution II: Technical Accuracy) and reproducible examples (Constitution II: Correctness First). Lab validation scripts must pass consistently in CI/CD without distro-specific workarounds.

**Constraints**:
- Free-tier GitHub Actions runners (Linux) run Ubuntu 22.04 by default
- ROS 2 Humble officially targets Ubuntu 22.04
- Iron (more recent) has fewer tutorials and less community adoption
- Learners likely have Ubuntu 22.04 LTS (long support window)

---

## Decision

**Use ROS 2 Humble for all Module 1 labs, code examples, and CI/CD validation.**

- Pin Ubuntu 22.04 LTS as the canonical learning environment
- Mandate Python 3.11+ for type hints and modern stdlib support (per spec clarification Q1)
- Use official ROS 2 Humble apt sources (`curl https://repo.ros2.org/ros.key | apt-key add -`)
- Document Iron compatibility notes (e.g., deprecations, package name changes) for migration pathways
- Add distro verification CI step: `source /opt/ros/humble/setup.bash && ros2 -v`

**Rationale**:
- Humble is stable, well-documented, and long-supported (until May 2027)
- Ubuntu 22.04 is widely available (default in GitHub Actions, common in academia)
- Reduces support burden for learners troubleshooting environment issues
- Enables simple CI/CD: no multi-distro matrix (cost & complexity trade-off accepted)
- Aligns with "Simplicity" principle (Constitution: Phase −1 gates)

---

## Consequences

**Positive**:
- Consistent, reproducible examples across all learners
- Stable DDS middleware (Cyclone DDS) with predictable QoS behavior
- Rich tutorial ecosystem and Stack Overflow support
- CI/CD pipeline simple: single Docker base image (ros:humble-ros-core)
- Minimal version drift issues in code examples

**Negative**:
- Learners on Fedora/CentOS/Arch must use Docker or WSL (acceptable; documented in quickstart)
- Future deprecations in Humble will require migration (low risk; 18-month notice from ROS 2 maintainers)
- Iron users must manually adapt examples (incompatibilities documented in migration guide)

**Risk**: If ROS 2 Humble reaches end-of-life before Module 2 launch (unlikely), learners must migrate examples. Mitigation: version spec frontmatter includes distro; future modules can pin different distro.

---

## Alternatives Considered

### Alt A: Multi-Distro Support (Humble + Iron)
- **Approach**: CI/CD matrix tests both Humble and Iron; examples include `#ifdef` comments or distro-specific branches
- **Pros**: Future-proof; attracts Iron users
- **Cons**: ~2x CI cost; confusing examples (comments clutter code); maintenance burden for 2 codebases
- **Rejected**: Violates Simplicity principle; added complexity not justified for Module 1 MVP

### Alt B: Iron (Latest Distro)
- **Approach**: Target Iron; document Humble compatibility notes
- **Pros**: Newer packages; longer support timeline
- **Cons**: Fewer tutorials; less community adoption; GitHub Actions runners use 22.04 (requires Docker override)
- **Rejected**: Learners will struggle with environment setup; contradicts pedagogical goal of low friction

### Alt C: Containerized Multi-Distro Workflow
- **Approach**: Provide Docker images (ros:humble, ros:iron); learners use `docker run` for all examples
- **Pros**: Environment reproducibility guaranteed; distro transparent
- **Cons**: Adds Docker learning curve; performance overhead; diverges from native use cases
- **Rejected**: Deferred to Module 2 (advanced); too much friction for Module 1 beginners

---

## References

- **Spec**: `specs/001-ros2-fundamentals/spec.md` — Technical Context: "Ubuntu 22.04, ROS 2 Humble, Python 3.11+"
- **Plan**: `specs/001-ros2-fundamentals/plan.md` — Section: "Target Platform"; Constitution Check
- **Constitution**: Articles II (Technical Accuracy), IX (Simplicity/Gates)
- **External**: ROS 2 Support Matrix: https://docs.ros.org/en/humble/Releases/Release-Humble-Hawksbill.html

---

## Implementation Notes

1. **Apt Sources Setup**:
   ```bash
   curl https://repo.ros2.org/ros.key | apt-key add -
   echo "deb [arch=amd64,arm64] http://repo.ros2.org/ubuntu $(lsb_release -cs) main" | tee /etc/apt/sources.list.d/ros2.list
   apt update && apt install ros-humble-ros-core
   ```

2. **CI/CD Validation**:
   - Add `scripts/validate-distro.sh`: checks `lsb_release -a` and `ros2 -v`
   - Fail CI if distro != Humble or OS != Ubuntu 22.04
   - Log distro version in test artifacts

3. **Documentation**:
   - Quickstart.md: Step 1 = "Verify Ubuntu 22.04 + ROS 2 Humble"
   - Add section: "Using Iron or Other Distros" (workarounds, known incompatibilities)
   - Migration guide (defer to Module 2): How to upgrade examples to Iron

4. **Spec Frontmatter**:
   ```yaml
   ---
   distro: ros2-humble
   os: ubuntu-22.04
   python: "3.11"
   tested_date: 2026-01-03
   ---
   ```

5. **Version Pinning in Tests**:
   - Store `distro_version` from `ros2 -v` in test logs
   - Fail if drift detected (e.g., Humble rolling forward → patch version mismatch)

---

## Sunset/Review

**Next Review**: 2026-04-03 (3 months)
**Conditions to Revisit**:
- ROS 2 Humble deprecation announcement (unlikely before May 2027)
- Iron adoption rate >30% in course analytics (trigger migration study)
- Module 2 planning requires different distro (documented in ADR-00X)

---

## Acceptance Criteria

- ✅ All Chapter 3 (rclpy) code examples run successfully on Ubuntu 22.04 + ROS 2 Humble + Python 3.11+
- ✅ CI/CD pipeline validates distro version before running tests
- ✅ Quickstart.md includes distro verification step
- ✅ Migration guide drafted (defer implementation to Module 2 ADR)
