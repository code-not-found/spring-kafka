# Spring Kafka Tutorials

[![Build](https://github.com/code-not-found/spring-kafka/actions/workflows/build.yml/badge.svg)](https://github.com/code-not-found/spring-kafka/actions/workflows/build.yml)
[![CodeQL](https://github.com/code-not-found/spring-kafka/actions/workflows/codeql.yml/badge.svg)](https://github.com/code-not-found/spring-kafka/actions/workflows/codeql.yml)
[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=code-not-found_spring-kafka&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=code-not-found_spring-kafka)
[![Coverage](https://sonarcloud.io/api/project_badges/measure?project=code-not-found_spring-kafka&metric=coverage)](https://sonarcloud.io/summary/new_code?id=code-not-found_spring-kafka)
[![MIT licensed](https://img.shields.io/badge/license-MIT-blue.svg)](./LICENSE)

Hands-on tutorials that get you up and running with [Spring for Apache Kafka](https://spring.io/projects/spring-kafka) in record time.

Every tutorial is a **self-contained Maven project** with detailed explanations, working source code and a test that proves it works. The explanation lives in the `README.md` of each folder, right next to the code it describes. Everything is built and tested on every change with **Spring Boot 4.2**, **Spring Kafka 4.2** and **Java 25**.

## What is Spring Kafka?

The Spring for Apache Kafka (`spring-kafka`) project applies **core Spring concepts** to the development of [Kafka](https://kafka.apache.org/)-based messaging solutions.

It provides a _template_ as a high-level abstraction for sending messages. It also contains support for message-driven POJOs with `@KafkaListener` annotations and a listener container. With Spring Boot, all of this is auto-configured from a few properties.

## Tutorials

The tutorials are ordered as a learning path. If you are new to Spring Kafka, start at the top.

_Would you like to see another tutorial? [Open an issue](https://github.com/code-not-found/spring-kafka/issues)._

### Basics

| Tutorial | What you will learn | Status |
| --- | --- | --- |
| [Spring Kafka Hello World Example](spring-kafka-hello-world/README.md) | Send and receive a message with `KafkaTemplate` and `@KafkaListener`, using Spring Boot auto-configuration | Up to date |

### Testing

| Tutorial | What you will learn | Status |
| --- | --- | --- |
| [Spring Kafka Embedded Unit Test Example](spring-kafka-unit-test-classrule/README.md) | Test a producer and a consumer against an embedded Kafka broker | Up to date |
| [Spring Kafka Single Embedded Broker for Multiple Tests](spring-kafka-test-single-embedded/README.md) | Share one embedded broker between all your test classes | Up to date |

### Serialization

| Tutorial | What you will learn | Status |
| --- | --- | --- |
| [Spring Kafka JSON Serializer Deserializer Example](spring-kafka-json/README.md) | Send and receive Java objects as JSON | Up to date |
| [Spring Kafka Apache Avro Serializer Deserializer Example](spring-kafka-avro/README.md) | Send and receive Avro messages with a custom serializer and deserializer | Up to date |

### Listeners

| Tutorial | What you will learn | Status |
| --- | --- | --- |
| [Spring Kafka Consume Multiple Topics Example](spring-kafka-multiple-topics/README.md) | Consume different message types from multiple topics | Up to date |
| [Spring Kafka Batch Listener Example](spring-kafka-batch-listener/README.md) | Receive messages in batches and configure the batch size | Up to date |

### Integration

| Tutorial | What you will learn | Status |
| --- | --- | --- |
| [Spring Kafka Spring Integration Example](spring-kafka-spring-integration-helloworld/README.md) | Send and receive messages through Spring Integration channels | Up to date |

## Requirements

* A JDK. The tutorials use **Java 25**, a free open source build is available from [Eclipse Temurin](https://adoptium.net/temurin/releases/?version=25). Spring Boot 4 runs on Java 17 and higher, so an older JDK works if you change the `java.version` property in the `pom.xml`.
* Nothing else: every project contains the [Maven wrapper](https://maven.apache.org/tools/wrapper/), so you build it with `./mvnw verify` (`mvnw verify` on Windows). Run `./mvnw verify` in the repository root to build all tutorials at once.
* The tests use an embedded Kafka broker, so you do not need to install Kafka or Docker to run them. To run an example against a real broker, see [Run Apache Kafka Locally](docs/run-kafka-locally.md).

## Looking for the old versions?

These tutorials used to target Spring Boot 1.5 and 2.1. That code is still available under the [`legacy` tag](https://github.com/code-not-found/spring-kafka/tree/legacy). Some tutorials there (a Spring Boot specific example, Avro with Twitter Bijection and a Java configuration example) were left out of this version because they are covered by the up-to-date tutorials above.

## References

* [Spring for Apache Kafka - Project](https://spring.io/projects/spring-kafka)
* [Spring for Apache Kafka - Reference Documentation](https://docs.spring.io/spring-kafka/reference/)
* [GitHub - spring-projects/spring-kafka](https://github.com/spring-projects/spring-kafka)
* [Stack Overflow - Spring-Kafka Questions](https://stackoverflow.com/questions/tagged/spring-kafka)
