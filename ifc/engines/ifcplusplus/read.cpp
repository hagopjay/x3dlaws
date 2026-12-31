// IFC++ by Fabian Gerold: one path and its guids a line, meshes as JSON
#include <cstdio>
#include <iostream>
#include <sstream>
#include <unistd.h>
#include <ifcpp/IFC4X3/Entities.h>
#include <ifcpp/geometry/GeometryConverter.h>
#include <ifcpp/geometry/GeometryInputData.h>
#include <ifcpp/geometry/MeshOps.h>
#include <ifcpp/model/BuildingModel.h>
#include <ifcpp/reader/ReaderSTEP.h>
using namespace IFC4X3;
struct Tri { std::vector<double> v; std::vector<uint32_t> f; };
static void add(const carve::mesh::MeshSet<3>& m, const carve::math::Matrix& M, Tri& t) { uint32_t b = t.v.size() / 3; for (auto& x : m.vertex_storage) { const vec3 p = M * x.v; t.v.insert(t.v.end(), {p.x, p.y, p.z}); } std::vector<uint32_t> k; MeshOps::triangulateMeshSet(m, k); for (auto i : k) t.f.push_back(b + i); }
static void walk(const ItemShapeData& g, const carve::math::Matrix& M, Tri& t) { for (auto& m : g.m_meshsets) add(*m, M, t); for (auto& m : g.m_meshsets_open) add(*m, M, t); for (auto& c : g.m_child_items) walk(*c, M, t); }
int main() {
  FILE* out = fdopen(dup(1), "w"); dup2(2, 1); std::string l;
  while (std::getline(std::cin, l)) {
    std::istringstream in(l); std::string path, g; in >> path; std::ostringstream o; o.precision(12);
    try {
      auto model = std::make_shared<BuildingModel>(); ReaderSTEP r; r.loadModelFromFile(path, model); auto s = std::make_shared<GeometrySettings>(); s->setNumVerticesPerCircle(64); GeometryConverter c(model, s); c.convertGeometry(); auto D = c.getShapeInputData(); o << "{\"els\":{"; bool first = true;
      while (in >> g) { auto i = D.find(g); if (i == D.end()) continue; Tri t; for (auto& x : i->second->getGeometricItems()) walk(*x, i->second->getTransform(), t); if (t.f.empty()) continue; o << (first ? "" : ",") << '"' << g << "\":[["; first = false; for (size_t k = 0; k < t.v.size(); k++) o << (k ? "," : "") << t.v[k]; o << "],["; for (size_t k = 0; k < t.f.size(); k++) o << (k ? "," : "") << t.f[k]; o << "]]"; }
      o << "}}";
    } catch (std::exception& e) { o.str(""); o << "{\"fail\":\"error\"}"; }
    fprintf(out, "%s\n", o.str().c_str()); fflush(out);
  }
}
