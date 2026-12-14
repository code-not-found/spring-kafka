# Spring Kafka Tutorials

[![Build](https://github.com/code-not-found/spring-kafka/actions/workflows/build.yml/badge.svg)](https://github.com/code-not-found/spring-kafka/actions/workflows/build.yml)
[![CodeQL](https://github.com/code-not-found/spring-kafka/actions/workflows/codeql.yml/badge.svg)](https://github.com/code-not-found/spring-kafka/actions/workflows/codeql.yml)
[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=code-not-found_spring-kafka&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=code-not-found_spring-kafka)
[![Coverage](https://sonarcloud.io/api/project_badges/measure?project=code-not-found_spring-kafka&metric=coverage)](https://sonarcloud.io/summary/new_code?id=code-not-found_spring-kafka)
[![MIT licensed](https://img.shields.io/badge/license-MIT-blue.svg)](./LICENSE)

Below tutorials will help you get up and running with [Spring Kafka](https://spring.io/projects/spring-kafka) in record time.

The best part?

They all come with **detailed explanations**, source code, and accompanying test cases. Every tutorial is a self-contained Maven project: the explanation is in the `README.md` of its folder, next to the code it describes.

So here we go.

## What is Spring Kafka?

The Spring for Apache Kafka (`spring-kafka`) project applies **core Spring concepts** to the development of [Kafka](https://kafka.apache.org/)-based messaging solutions.

It provides a _template_ as a high-level abstraction for sending messages. It also contains support for message-driven POJOs with `@KafkaListener` annotations and a listener container.

Spring Kafka is a [Spring main project](https://spring.io/projects).

## Tutorials

_If you would like to request a new tutorial, [open an issue](https://github.com/code-not-found/spring-kafka/issues)._

| Tutorial | Status |
| --- | --- |
| [Spring Kafka Hello World Example](spring-kafka-hello-world/README.md) | Up to date |
| [Spring Kafka Embedded Unit Test Example](spring-kafka-unit-test-classrule/README.md) | Update pending |
| [Spring Kafka Spring Boot Example](spring-kafka-boot/README.md) | Update pending |
| [Spring Kafka Batch Listener Example](spring-kafka-batch-listener/README.md) | Update pending |
| [Spring Kafka JSON Serializer Deserializer Example](spring-kafka-json/README.md) | Update pending |
| [Spring Kafka Apache Avro Serializer Deserializer Example](spring-kafka-avro/README.md) | Update pending |
| [Spring Kafka Avro Bijection Example](spring-kafka-avro-bijection/README.md) | Update pending |
| [Spring Kafka Integration Example](spring-kafka-spring-integration-helloworld/README.md) | Update pending |
| [Spring Kafka Consume Multiple Topics Example](spring-kafka-multiple-topics/README.md) | Update pending |
| [Spring Kafka Single Embedded Broker for Multiple Tests](spring-kafka-test-single-embedded/README.md) | Update pending |

_"Update pending" means the tutorial still uses the versions it was originally written for. The tutorials are being updated one by one to the latest Spring Boot and Java LTS._

## Requirements

* A JDK. The up-to-date tutorials use **Java 25**, a free open source build is available from [Eclipse Temurin](https://adoptium.net/temurin/releases/?version=25).
* Nothing else: every project contains the [Maven wrapper](https://maven.apache.org/tools/wrapper/), so you can build it with `./mvnw verify` (`mvnw verify` on Windows). Run `./mvnw verify` in the repository root to build all up-to-date tutorials at once.

## References

* [Spring for Apache Kafka - Project](https://spring.io/projects/spring-kafka)
* [Spring for Apache Kafka - Reference Documentation](https://docs.spring.io/spring-kafka/reference/)
* [GitHub - spring-projects/spring-kafka](https://github.com/spring-projects/spring-kafka)
* [Stack Overflow - Spring-Kafka Questions](https://stackoverflow.com/questions/tagged/spring-kafka)
