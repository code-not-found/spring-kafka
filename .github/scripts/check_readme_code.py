"""Check that the code and the versions shown in the tutorial READMEs match the source code.

Every java, xml, yaml (or yml), json, properties, html, xhtml, css, sql and proto code block in a
tutorial README.md must be the content (or an excerpt) of a file in the same tutorial folder.
Indentation is ignored, so an excerpt may be un-indented. Put <!-- readme-check: skip --> on
the line before a block that is an illustration rather than a copy of the code.

Every code block names its language. text, bash, shell and mermaid blocks are not checked. Any
other language fails, so a typo or a new language is never skipped without notice: add it to
CHECKED_LANGUAGES or UNCHECKED_LANGUAGES.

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
e.g. "* gRPC Java 1.84 (managed by Spring Boot)" or "* PrimeFaces 16.0 (managed by JoinFaces)".
When the pom.xml does not set the property, a version managed by Spring Boot is compared with
the spring-boot-dependencies BOM of the tutorial's Spring Boot version, read from ~/.m2 or else
downloaded from Maven Central; BOOT_BOM_PROPERTIES names the BOM property of each tool. A tool
from that list without the marker fails, and so does a tool managed by Spring Boot that isn't in
the list. A version managed by another BOM is skipped: check it by hand when that BOM changes.

The local user name in captured output must be masked as CodeNotFound: in the "Starting ..." log
line of Spring Boot ("started by CodeNotFound in ...") and in Windows paths (C:\\Users\\CodeNotFound).

Usage: python .github/scripts/check_readme_code.py [repository root]
"""

import pathlib
import re
import sys
import time
import urllib.request

CHECKED_LANGUAGES = {"java", "xml", "yaml", "yml", "json", "properties", "html", "xhtml", "css",
                     "sql", "proto"}
UNCHECKED_LANGUAGES = {"text", "bash", "shell", "mermaid"}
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
BOOT_MARKER = "(managed by Spring Boot)"
BOOT_BOM_PROPERTIES = {
    "Apache ActiveMQ": "activemq.version",
    "Apache Artemis": "artemis.version",
    "Apache Tomcat": "tomcat.version",
    "gRPC Java": "grpc-java.version",
    "H2 Database": "h2.version",
    "Jackson": "jackson-bom.version",
    "Protocol Buffers": "protobuf-java.version",
    "Selenium": "selenium.version",
    "Spring Batch": "spring-batch.version",
    "Spring gRPC": "spring-grpc.version",
    "Spring Integration": "spring-integration.version",
    "Spring Kafka": "spring-kafka.version",
    "Spring Security": "spring-security.version",
    "Spring WS": "spring-ws.version",
    "Thymeleaf": "thymeleaf.version",
}
BOOT_BOM_PATH = "org/springframework/boot/spring-boot-dependencies/{0}/spring-boot-dependencies-{0}.pom"
# Maven Central rate-limits the GitHub runners now and then (429): fall back to its Google mirror
REPOSITORIES = ["https://repo.maven.apache.org/maven2",
                "https://maven-central.storage-download.googleapis.com/maven2"]
FENCE = re.compile(r"^[ \t]*```(.*)$")  # indented too, as in a list
TOOLS = ["Maven", "Spring Boot", "Java", *TOOL_PROPERTIES,
         *(tool for tool in BOOT_BOM_PROPERTIES if tool not in TOOL_PROPERTIES)]
TOOL = re.compile(r"^[*-] (" + "|".join(map(re.escape, TOOLS)) + r") (\d+(?:\.\d+)*)\b(.*)$",
                  re.MULTILINE)
BOOT_MANAGED_TOOL = re.compile(r"^[*-] (.+?) \d+(?:\.\d+)*\b.*" + re.escape(BOOT_MARKER),
                               re.MULTILINE)
INITIALIZR_BOOT_VERSION = re.compile(r"start\.spring\.io/[^)\s]*platformVersion=([\d.]+)")
MASKED_USER = "CodeNotFound"
LOCAL_USERS = [
    re.compile(r"with PID \d+ \(.*?started by (.+?) in "),
    re.compile(r"\b[A-Za-z]:[\\/]Users[\\/]([^\\/\s<>]+)"),
]


def lines(text):
    """Lines without indentation, trailing whitespace and blank lines."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def contains(source, block):
    size = len(block)
    return any(source[i:i + size] == block for i in range(len(source) - size + 1))


def code_blocks(readme):
    """(line number, language, code, skip marker before it) of each fenced code block. The
    language is "" when the fence names none, the code None when the block is never closed."""
    opening, body, previous = None, [], ""
    for number, line in enumerate(readme.splitlines(), start=1):
        fence = FENCE.match(line)
        if opening is None:
            if fence:
                info = fence.group(1).split()
                opening, body = (number, info[0] if info else "", previous.endswith(SKIP_MARKER)), []
        elif fence and not fence.group(1).strip():
            yield opening[0], opening[1], "\n".join(body), opening[2]
            opening = None
        else:
            body.append(line)
        if line.strip():
            previous = line.strip()
    if opening:
        number, language, skipped = opening
        yield number, language, None, skipped


def check_tutorial(folder):
    sources = [
        lines(path.read_text(encoding="utf-8"))
        for path in folder.rglob("*")
        if path.is_file() and path.suffix in SOURCE_SUFFIXES and "target" not in path.parts
    ]
    readme = (folder / "README.md").read_text(encoding="utf-8")
    problems = []
    for line_number, language, code, skipped in code_blocks(readme):
        where = f"{folder.name}/README.md:{line_number}"
        if code is None:
            problems.append(f"{where}: code block is never closed")
        elif not language:
            problems.append(f"{where}: code block names no language, e.g. ```java or ```text")
        elif language not in CHECKED_LANGUAGES | UNCHECKED_LANGUAGES:
            problems.append(f"{where}: unknown language '{language}': add it to CHECKED_LANGUAGES "
                            f"or UNCHECKED_LANGUAGES in this script")
        elif language in CHECKED_LANGUAGES and not skipped:
            block = lines(code)
            if block and not any(contains(source, block) for source in sources):
                problems.append(f"{where}: {language} block starting with '{block[0]}' does not "
                                f"match any file in {folder.name}/")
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


def download(urls):
    errors = []
    for attempt, url in enumerate(urls * 2):
        time.sleep(5 * attempt)
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                return response.read().decode("utf-8")
        except OSError as error:
            errors.append(f"{url}: {error}")
    raise OSError("; ".join(errors))


boot_boms = {}


def boot_bom(version):
    """The version properties of the spring-boot-dependencies BOM of a Spring Boot version."""
    if version not in boot_boms:
        path = BOOT_BOM_PATH.format(version)
        local = pathlib.Path.home() / ".m2" / "repository" / path
        text = (local.read_text(encoding="utf-8") if local.exists()
                else download([f"{repository}/{path}" for repository in REPOSITORIES]))
        boot_boms[version] = dict(re.findall(r"<([\w.-]+\.version)>([^<]+)</\1>", text))
    return boot_boms[version]


def line_of(text, position):
    return text.count("\n", 0, position) + 1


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
        where = f"{folder.name}/README.md:{line_of(readme, position)}"
        expected, source, hint = actual.get(tool), f"{folder.name}/", ""
        if (expected is None and BOOT_MARKER in rest and tool in BOOT_BOM_PROPERTIES
                and actual["Spring Boot"]):
            source = f"the BOM of Spring Boot {actual['Spring Boot']}"
            try:
                expected = boot_bom(actual["Spring Boot"]).get(BOOT_BOM_PROPERTIES[tool])
            except OSError as error:
                problems.append(f"{where}: cannot read {source}: {error}")
                continue
        elif expected is None and MANAGED_MARKER in rest:
            continue
        elif expected is None and tool in BOOT_BOM_PROPERTIES:
            hint = f": write '* {tool} {version} {BOOT_MARKER}' when Spring Boot manages it"
        if not matches(version, expected):
            problems.append(f"{where}: shows {tool} {version}, but {source} uses "
                            f"{expected or 'no version'}{hint}")
    for match in BOOT_MANAGED_TOOL.finditer(readme):
        if match.group(1) not in BOOT_BOM_PROPERTIES:
            problems.append(f"{folder.name}/README.md:{line_of(readme, match.start())}: "
                            f"{match.group(1)} is managed by Spring Boot, but not in "
                            f"BOOT_BOM_PROPERTIES: add its BOM property to this script")
    return problems


def check_local_users(folder):
    """The name itself is not printed: the build log is public."""
    readme = (folder / "README.md").read_text(encoding="utf-8")
    return [
        f"{folder.name}/README.md:{number}: shows a local user name, replace it by {MASKED_USER}"
        for number, line in enumerate(readme.splitlines(), 1)
        if any(match.group(1) != MASKED_USER
               for pattern in LOCAL_USERS for match in pattern.finditer(line))
    ]


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    tutorials = sorted(p.parent for p in root.glob("*/README.md") if (p.parent / "pom.xml").exists())
    problems = [problem for folder in tutorials for problem in check_tutorial(folder)]
    version_problems = [problem for folder in tutorials for problem in check_versions(folder)]
    user_problems = [problem for folder in tutorials for problem in check_local_users(folder)]
    for problem in problems + version_problems + user_problems:
        print(problem)
    print(f"Checked {len(tutorials)} tutorials: {len(problems)} code block(s) and "
          f"{len(version_problems)} version(s) out of sync, "
          f"{len(user_problems)} local user name(s) shown.")
    return 1 if problems or version_problems or user_problems else 0


if __name__ == "__main__":
    sys.exit(main())
