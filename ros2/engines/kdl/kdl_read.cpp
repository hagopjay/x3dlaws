// Reads a URDF with ROS 2's kdl_parser and prints mass matrix, weight torque and link places.
// kdl_read FILE NQ (name value)... for each question on stdin; one line of numbers for each.
#include <kdl_parser/kdl_parser.hpp>
#include <kdl/treeidsolver_recursive_newton_euler.hpp>
#include <kdl/treefksolverpos_recursive.hpp>
#include <iostream>
#include <iomanip>
#include <sstream>
int main(int c, char** v) {
  KDL::Tree t; if (!kdl_parser::treeFromFile(v[1], t)) { std::cout << "fail\n"; return 0; }
  std::map<std::string, std::pair<std::string, unsigned>> J; for (auto& s : t.getSegments()) { auto& j = GetTreeElementSegment(s.second).getJoint(); if (j.getType() != KDL::Joint::Fixed) J[j.getName()] = {s.first, GetTreeElementQNr(s.second)}; }
  const unsigned n = t.getNrOfJoints(); std::cout << std::setprecision(15) << "joints"; for (auto& j : J) std::cout << ' ' << j.first; std::cout << "\nlinks"; for (auto& s : t.getSegments()) std::cout << ' ' << s.first; std::cout << "\n"; std::string l;
  while (std::getline(std::cin, l)) {
    std::istringstream in(l); std::string k; double x; KDL::JntArray q(n), z(n), a(n), f(n); while (in >> k >> x) if (J.count(k)) q(J[k].second) = x; KDL::WrenchMap none;
    KDL::TreeIdSolver_RNE g(t, KDL::Vector(0, 0, -9.81)), o(t, KDL::Vector::Zero()); g.CartToJnt(q, z, z, none, f); std::cout << "G"; for (auto& j : J) std::cout << ' ' << f(j.second.second); std::cout << "\nM";
    for (auto& i : J) { KDL::SetToZero(a); a(i.second.second) = 1; o.CartToJnt(q, z, a, none, f); for (auto& j : J) std::cout << ' ' << f(j.second.second); }
    KDL::TreeFkSolverPos_recursive fk(t); std::cout << "\nX"; for (auto& s : t.getSegments()) { KDL::Frame F; fk.JntToCart(q, F, s.first); for (int r = 0; r < 3; r++) { for (int w = 0; w < 3; w++) std::cout << ' ' << F.M(r, w); std::cout << ' ' << F.p(r); } } std::cout << "\n";
  }
}
