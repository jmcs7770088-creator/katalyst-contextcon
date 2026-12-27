#!/usr/bin/env python3
"""33-node center operator lattice. Workspace-only and testable."""
import math
import sys

OMEGA_G = 0.835102
ZETA_H = 0.001756
LAMBDA = 1.0 - OMEGA_G
SHELLS = (6, 9, 17)


class Operator:
    def __init__(self):
        self.omega_g = OMEGA_G
        self.zeta_h = ZETA_H
        self.lambda_ = LAMBDA
        self.phase = 0.0
        self.spacers = {}
        self.tick_count = 0

    def judge_spacer(self, fragment, stacked_true):
        score = self.spacers.get(fragment, 0) + (1 if stacked_true else -1)
        if score < 0:
            self.spacers.pop(fragment, None)
            return False
        self.spacers[fragment] = score
        return True


class MirrorNode:
    def __init__(self, shell, index, count, radius):
        self.shell = shell
        self.index = index
        self.angle = 2.0 * math.pi * index / count
        self.radius = radius
        self.state = 0.0


class CenterLattice:
    def __init__(self):
        self.operator = Operator()
        self.shells = []
        radii = (1.0, 2.0, 3.0)
        for shell_index, count in enumerate(SHELLS):
            self.shells.append([
                MirrorNode(shell_index, i, count, radii[shell_index])
                for i in range(count)])
        self.frame_scale = 1.0
        self.crossings = 0

    @property
    def node_count(self):
        return 1 + sum(SHELLS)

    def tick(self):
        before = (self.operator.omega_g, self.operator.zeta_h,
                  self.operator.lambda_, self.operator.phase)
        advance = 2.0 * math.pi * ZETA_H
        for shell in self.shells:
            for node in shell:
                old = node.angle
                node.angle = (node.angle + advance) % (2.0 * math.pi)
                if int(old / (math.pi / 3)) != int(node.angle / (math.pi / 3)):
                    self.crossings += 1
            if len(shell) % 2 == 0:
                for i in range(len(shell) // 2):
                    a = shell[i]
                    b = shell[i + len(shell) // 2]
                    mean = 0.5 * (a.state - b.state)
                    a.state, b.state = mean, -mean
        delta = ZETA_H * OMEGA_G / (1.0 + LAMBDA * self.frame_scale)
        self.frame_scale += min(delta, 0.02)
        self.operator.tick_count += 1
        assert before == (self.operator.omega_g, self.operator.zeta_h,
                          self.operator.lambda_, self.operator.phase)

    def save_state(self):
        return {"frame_scale": self.frame_scale,
                "crossings": self.crossings,
                "tick_count": self.operator.tick_count,
                "angles": [[n.angle for n in s] for s in self.shells],
                "spacers": dict(self.operator.spacers)}

    def load_state(self, state):
        self.frame_scale = float(state.get("frame_scale", 1.0))
        self.crossings = int(state.get("crossings", 0))
        self.operator.tick_count = int(state.get("tick_count", 0))
        for shell, saved in zip(self.shells, state.get("angles") or []):
            for node, angle in zip(shell, saved):
                node.angle = float(angle)
        self.operator.spacers = dict(state.get("spacers") or {})


def run_tests():
    lattice = CenterLattice()
    assert lattice.node_count == 33
    for _ in range(10000):
        lattice.tick()
    assert lattice.operator.phase == 0.0
    assert lattice.operator.judge_spacer("test", True)
    assert not lattice.operator.judge_spacer("bad", False)
    print("ALL TESTS PASS")
    print("33 nodes, 10,000 frames", lattice.frame_scale)


if __name__ == "__main__":
    if "--test" in sys.argv:
        run_tests()
    else:
        lattice = CenterLattice()
        for _ in range(1000):
            lattice.tick()
        print("33 nodes, operator at center")
