"""Check that the code and the versions shown in the tutorial READMEs match the source code.

Every java, xml, yaml, json, properties, html, xhtml, css, sql and proto code block in a tutorial
README.md must be the content (or an excerpt) of a file in the same tutorial folder.
Indentation is ignored, so an excerpt may be un-indented. Put <!-- readme-check: skip --> on
the line before a block that is an illustration rather than a copy of the code.

The versions in the "Tools used" list of a tutorial README.md must match the Maven wrapper
and the pom.xml of the tutorial, for example "Maven 3.10" for a wrapper that downloads Maven
3.10.3. So must the Spring Boot version in a pre-filled Spring Initializr link. These tools
are checked:

* Maven: the version in .mvn/wrapper/maven-wrapper.properties
* Spring Boot: the version of the <parent> in the pom.xml
* Java: the java.version property
* the tools in TOOL_PROPERTIES: the pom.xml property named there, e.g. joinfaces.version

Only the tools a README lists are checked, so a plain Java tutorial without Spring Boot simply
leaves "* Spring Boot" out of its list.

A version that is managed by a BOM is not in the pom.xml. Write it with "(managed by ...)",
e.g. "* PrimeFaces 16.0 (managed by JoinFaces)" or "* gRPC Java 1.84 (managed by Spring Boot)":
it is skipped when the pom.xml does not set the property, so check it by hand when the BOM
changes.

Usage: python .github/scripts/check_readme_code.py [repository root]
"""

import pathlib
import re
import sys

CHECKED_LANGUAGES = {"java", "xml", "yaml", "json", "properties", "html", "xhtml", "css", "sql",
                     "proto"}
SOURCE_SUFFIXES = {".java", ".xml", ".wsdl", ".xsd", ".yml", ".yaml", ".json", ".avsc",
                   ".properties", ".xhtml", ".html", ".css", ".sql", ".proto"}
SKIP_MARKER = "<!-- readme-check: skip -->"
TOOL_PROPERTIES = {
    "Apache Avro": "avro.version",
    "JoinFaces": "joinfaces.version",
    "PrimeFaces": "primefaces.version",
    "Mojarra": "mojarra.version",
    "Weld": "weld.version",
    "Apache Tomcat": "tomcat.version",
    "Jetty": "jetty.version",
    "WildFly": "wildfly.version",
    "Open Liberty": "liberty.version",
    "Spring gRPC": "spring-grpc.version",
    "gRPC Java": "grpc-java.version",
    "Protocol Buffers": "protobuf-java.version",
    "Jakarta XML Binding": "jakarta.xml.bind-api.version",
    "Eclipse Implementation of JAXB": "jaxb-runtime.version",
    "JUnit": "junit.version",
    "AssertJ": "assertj.version",
    "SLF4J": "slf4j.version",
    "Logback": "logback.version",
    "Log4j": "log4j2.version",
    "Apache CXF": "cxf.version",
    "Spring Framework": "spring.version",
    "Jakarta Messaging": "jakarta.jms-api.version",
    "Apache ActiveMQ": "activemq.version",
    "Jackson": "jackson.version",
}
MANAGED_MARKER = "(managed by "
BLOCK = re.compile(r"^```(\w+)\n(.*?)^```", re.MULTILINE | re.DOTALL)
TOOL = re.compile(r"^\* (Maven|Spring Boot|Java|" + "|".join(map(re.escape, TOOL_PROPERTIES))
                  + r") (\d+(?:\.\d+)*)\b(.*)$", re.MULTILINE)
INITIALIZR_BOOT_VERSION = re.compile(r"start\.spring\.io/[^)\s]*platformVersion=([\d.]+)")


def lines(text):
    """Lines without indentation, trailing whitespace and blank lines."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def contains(source, block):
    size = len(block)
    return any(source[i:i + size] == block for i in range(len(source) - size + 1))


def check_tutorial(folder):
    sources = [
        lines(path.read_text(encoding="utf-8"))
        for path in folder.rglob("*")
        if path.is_file() and path.suffix in SOURCE_SUFFIXES and "target" not in path.parts
    ]
    readme = (folder / "README.md").read_text(encoding="utf-8")
    problems = []
    for match in BLOCK.finditer(readme):
        language, code = match.group(1), match.group(2)
        if language not in CHECKED_LANGUAGES:
            continue
        line_number = readme.count("\n", 0, match.start()) + 1
        if readme[:match.start()].rstrip().endswith(SKIP_MARKER):
            continue
        block = lines(code)
        if block and not any(contains(source, block) for source in sources):
            problems.append(f"{folder.name}/README.md:{line_number}: {language} block "
                            f"starting with '{block[0]}' does not match any file in {folder.name}/")
    return problems


def find(pattern, path):
    match = re.search(pattern, path.read_text(encoding="utf-8"), re.DOTALL) if path.exists() else None
    return match.group(1) if match else None


def actual_versions(folder):
    """The versions the tutorial really uses, by the name used in the "Tools used" list."""
    pom = folder / "pom.xml"
    versions = {
        "Maven": find(r"apache-maven-([\d.]+)-bin",
                      folder / ".mvn" / "wrapper" / "maven-wrapper.properties"),
        "Spring Boot": find(r"<parent>.*?<version>([^<]+)</version>", pom),
        "Java": find(r"<java\.version>([^<]+)</java\.version>", pom),
    }
    for tool, prop in TOOL_PROPERTIES.items():
        versions[tool] = find(rf"<{re.escape(prop)}>([^<]+)</{re.escape(prop)}>", pom)
    return versions


def matches(shown, actual):
    """'3.10' matches '3.10.3': the shown version is the start of the actual one."""
    return actual is not None and actual.split(".")[:len(shown.split("."))] == shown.split(".")


def check_versions(folder):
    readme = (folder / "README.md").read_text(encoding="utf-8")
    actual = actual_versions(folder)
    shown = [(m.group(1), m.group(2), m.group(3), m.start()) for m in TOOL.finditer(readme)]
    shown += [("Spring Boot", m.group(1), "", m.start())
              for m in INITIALIZR_BOOT_VERSION.finditer(readme)]
    problems = []
    for tool, version, rest, position in shown:
        if actual[tool] is None and MANAGED_MARKER in rest:
            continue
        if not matches(version, actual[tool]):
            line_number = readme.count("\n", 0, position) + 1
            problems.append(f"{folder.name}/README.md:{line_number}: shows {tool} {version}, "
                            f"but {folder.name}/ uses {actual[tool] or 'no version'}")
    return problems


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    tutorials = sorted(p.parent for p in root.glob("*/README.md") if (p.parent / "pom.xml").exists())
    problems = [problem for folder in tutorials for problem in check_tutorial(folder)]
    version_problems = [problem for folder in tutorials for problem in check_versions(folder)]
    for problem in problems + version_problems:
        print(problem)
    print(f"Checked {len(tutorials)} tutorials: {len(problems)} code block(s) and "
          f"{len(version_problems)} version(s) out of sync.")
    return 1 if problems or version_problems else 0


if __name__ == "__main__":
    sys.exit(main())
