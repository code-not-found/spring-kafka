# Spring Kafka Hello World Example

_This tutorial is also on [codenotfound.com](https://codenotfound.com/blog/spring-kafka-hello-world/)._

This guide walks you through the process of sending and receiving a message with [Spring for Apache Kafka](https://spring.io/projects/spring-kafka), [Spring Boot](https://spring.io/projects/spring-boot) and [Maven](https://maven.apache.org/). It is the starting point for the other tutorials in this repository, so it is a good place to begin if you are new to Spring Kafka.

## What You Will Build

You will build an application with a **sender** that publishes a message to a Kafka topic and a **receiver** that consumes it. An automated test proves that the message makes the round trip, using an embedded Kafka broker.

## What You Need

* About 11 minutes to read
* A favorite text editor or IDE
* A JDK, version 17 or later. The example uses Java 25.
* Nothing else: the Maven wrapper downloads Maven for you, and the test starts its own Kafka broker, so you don't need to install Maven, Kafka or Docker.

> [!TIP]
> If you want to learn more about Spring Kafka, head over to the [Spring Kafka tutorials page](../README.md).

## What is Spring Kafka?

The Spring for Apache Kafka (`spring-kafka`) project **applies core Spring concepts** to the development of [Kafka](https://kafka.apache.org/)-based messaging solutions.

It provides a _template_ as a high-level abstraction for sending messages. It also contains support for message-driven POJOs with `@KafkaListener` annotations and a listener container.

Spring Kafka is a [Spring main project](https://spring.io/projects).

To show how Spring Kafka works, let's create a simple Hello World example.

## General Project Overview

Tools used:

* Spring Kafka 4.2 (managed by Spring Boot)
* Spring Boot 4.2
* Java 25
* Maven 3.10 (provided by the Maven wrapper)

Our project has the following directory structure:

```text
spring-kafka-hello-world
├── .mvn/wrapper/maven-wrapper.properties
├── mvnw
├── mvnw.cmd
├── pom.xml
└── src
    ├── main
    │   ├── java/com/codenotfound/kafka
    │   │   ├── SpringKafkaApplication.java
    │   │   ├── consumer
    │   │   │   └── Receiver.java
    │   │   └── producer
    │   │       └── Sender.java
    │   └── resources
    │       └── application.yml
    └── test
        └── java/com/codenotfound/kafka
            └── SpringKafkaApplicationTest.java
```

## Maven Setup

We build and run our example using **Maven**. You do not need to install it: the project contains the [Maven wrapper](https://maven.apache.org/tools/wrapper/) (`mvnw` and `mvnw.cmd`) that downloads the right Maven version for you. The only thing you need is a **JDK**. This example uses **Java 25**, the current long-term support (LTS) release. You can download a free, open source build from [Eclipse Temurin](https://adoptium.net/temurin/releases/?version=25).

> [!NOTE]
> Spring Boot 4 runs on Java 17 and higher. If you are not on Java 25 yet, change the `java.version` property in the `pom.xml` to the version you have installed (for example `17` or `21`). The example builds and its test passes on Java 17 as well.

Let's use [Spring Initializr](https://start.spring.io/) to generate our Maven project. The below link opens Spring Initializr with all the options of this example already filled in. The only dependency selected is **Spring for Apache Kafka**.

**[Open the pre-filled Spring Initializr form](https://start.spring.io/#!type=maven-project&language=java&platformVersion=4.2.1&packaging=jar&jvmVersion=25&groupId=com.codenotfound&artifactId=spring-kafka-hello-world&name=spring-kafka-hello-world&description=Spring%20Kafka%20Hello%20World%20Example&packageName=com.codenotfound.kafka&dependencies=kafka)**

Click `Generate` to generate and download the Spring Boot project template. At the root of the project, you'll find a `pom.xml` file which is the XML representation of the Maven project.

To avoid having to manage the version compatibility of the different Spring dependencies, we inherit the defaults from the `spring-boot-starter-parent` parent POM.

The generated project contains [Spring Boot Starters](https://docs.spring.io/spring-boot/reference/using/build-systems.html#using.build-systems.starters) that manage the different Spring dependencies:

* `spring-boot-starter-kafka` brings in Spring Kafka together with the Spring Boot auto-configuration for it. This includes logging and YAML support from the core starter.
* `spring-boot-starter-kafka-test` is a test-scoped starter. It includes the libraries to test Spring Boot applications ([JUnit](https://junit.org/), [AssertJ](https://assertj.github.io/doc/) and [Mockito](https://site.mockito.org/)) and `spring-kafka-test`, which gives us an embedded Kafka broker to use in our test.

> [!NOTE]
> Each **version of Spring Kafka is built for a specific version of the Apache Kafka client** (`kafka-clients`), and Spring Boot manages both for you. Spring Boot 4.2 uses Spring Kafka 4.2 with the Kafka 4.4 client. The client can talk to brokers of other versions too: a Kafka 4.x client works with brokers from version 2.1 onwards. The [Spring for Apache Kafka project page](https://spring.io/projects/spring-kafka#overview) has a table that shows which `kafka-clients` and Spring Boot versions belong to each Spring Kafka version. Scroll down to the _Kafka Client and Spring Boot Compatibility_ section on the _Overview_ tab.

In the plugins section, you'll find the [Spring Boot Maven Plugin](https://docs.spring.io/spring-boot/maven-plugin/): `spring-boot-maven-plugin`. It allows us to build a single, runnable "uber-jar". This is a convenient way to execute and transport code. Also, the plugin allows you to start the example via a Maven command.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>

  <parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>4.2.1</version>
    <relativePath /> <!-- lookup parent from repository -->
  </parent>

  <groupId>com.codenotfound</groupId>
  <artifactId>spring-kafka-hello-world</artifactId>
  <version>0.0.1-SNAPSHOT</version>

  <name>spring-kafka-hello-world</name>
  <description>Spring Kafka Hello World Example</description>
  <url>https://github.com/code-not-found/spring-kafka/tree/master/spring-kafka-hello-world</url>

  <properties>
    <java.version>25</java.version>
  </properties>

  <dependencies>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-kafka</artifactId>
    </dependency>

    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-kafka-test</artifactId>
      <scope>test</scope>
    </dependency>
  </dependencies>

  <build>
    <plugins>
      <plugin>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-maven-plugin</artifactId>
      </plugin>
    </plugins>
  </build>

  <profiles>
    <profile>
      <!-- hides JVM warnings in the test output that are not caused by our code: the Mockito agent
        being loaded dynamically (and the class data sharing warning it causes) and Kafka's use of
        sun.misc.Unsafe (options exist as of Java 24) -->
      <id>quiet-tests</id>
      <activation>
        <jdk>[24,)</jdk>
      </activation>
      <properties>
        <argLine>-Xshare:off -XX:+EnableDynamicAgentLoading --sun-misc-unsafe-memory-access=allow</argLine>
      </properties>
    </profile>
  </profiles>

</project>
```

The `quiet-tests` profile at the bottom is not needed for Spring Kafka. On Java 24 and newer it passes a few JVM options to the tests, which hide warnings that are not caused by our code: Mockito's agent being loaded dynamically and Kafka's use of `sun.misc.Unsafe`. The profile only activates on Java 24 and newer, as older versions don't know these options. All examples in this repository contain it.

## Spring Boot Setup

We use Spring Boot so that we have a Spring Kafka application that you can "just run". Start by creating a `SpringKafkaApplication` class. It contains the `main()` method that uses Spring Boot's `SpringApplication.run()` to launch the application.

> [!NOTE]
> `@SpringBootApplication` is a convenience annotation that adds `@Configuration`, `@EnableAutoConfiguration`, and `@ComponentScan`.

For more information on Spring Boot, check the [Spring Boot getting started guide](https://spring.io/guides/gs/spring-boot/).

```java
package com.codenotfound.kafka;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class SpringKafkaApplication {

  public static void main(String[] args) {
    SpringApplication.run(SpringKafkaApplication.class, args);
  }
}
```

Spring Boot **auto-configures Spring Kafka** for us. Because `spring-kafka` is on the classpath, Spring Boot creates the Kafka beans we need with sensible defaults, so we don't write any Kafka configuration code. We only set properties when we want something other than the default. The table shows which beans Spring Boot creates, what uses them and which properties configure them:

| Bean created by Spring Boot | Used by | Configured by |
| --- | --- | --- |
| `ProducerFactory` | the `KafkaTemplate`, to create Kafka producers | `spring.kafka.bootstrap-servers` and `spring.kafka.producer.*` |
| `KafkaTemplate` | our `Sender`, to send messages | `spring.kafka.template.*` (for example a default topic) |
| `ConsumerFactory` | the listener container factory, to create Kafka consumers | `spring.kafka.bootstrap-servers` and `spring.kafka.consumer.*` |
| `ConcurrentKafkaListenerContainerFactory` | every `@KafkaListener` method, like the one in our `Receiver` | `spring.kafka.listener.*` |

Create an `application.yml` [YAML](https://yaml.org/) properties file under `src/main/resources`. The properties under `spring.kafka` are [picked up by Spring Boot](https://docs.spring.io/spring-boot/reference/messaging/kafka.html) to configure these beans.

```yaml
spring:
  kafka:
    # list of host:port pairs used for establishing the initial connections to the Kafka cluster
    bootstrap-servers: localhost:9092
    consumer:
      # allows a pool of processes to divide the work of consuming and processing records
      group-id: helloworld
      # automatically reset the offset to the earliest offset
      auto-offset-reset: earliest

logging:
  level:
    root: WARN
    com.codenotfound: INFO
```

This is what each property does, and which bean it ends up in:

* `bootstrap-servers` is the address of the Kafka broker. Both the `ProducerFactory` and the `ConsumerFactory` use it, so the `KafkaTemplate` and the listener connect to the same broker.
* `consumer.group-id` goes to the `ConsumerFactory`. It is the consumer group of our `@KafkaListener`. Kafka divides the partitions of a topic over the consumers in a group.
* `consumer.auto-offset-reset` also goes to the `ConsumerFactory`. When the group has no committed offset yet, `earliest` makes the listener start reading at the beginning of the topic. This way it also receives a message that was sent before the listener was connected.
* We don't set any `spring.kafka.producer.*`, `spring.kafka.template.*` or `spring.kafka.listener.*` properties, so the `ProducerFactory`, the `KafkaTemplate` and the listener container factory use their defaults.

A message in Kafka is a key-value pair with a small amount of associated metadata. As Kafka stores and transports `byte` arrays, the key and value need to be serialized. Spring Boot uses the `StringSerializer` and `StringDeserializer` by default, which is exactly what we need as this example sends and receives a simple `String`.

> [!NOTE]
> If you would like to send more complex objects you could, for example, use an Avro Kafka serializer or the `JacksonJsonSerializer` that ships with Spring Kafka. These are covered in the [other Spring Kafka tutorials](../README.md).

For a complete list of the available properties, consult the [Spring Boot reference documentation](https://docs.spring.io/spring-boot/appendix/application-properties/index.html#appendix.application-properties.integration) (look for the `spring.kafka.*` entries).

## Create a Spring Kafka Message Producer

For sending messages we use the `KafkaTemplate`, which wraps a `Producer` and provides [convenience methods](https://docs.spring.io/spring-kafka/reference/kafka/sending-messages.html) to send data to Kafka topics. The template provides asynchronous send methods which return a `CompletableFuture`.

In the below `Sender` class, the `KafkaTemplate` is injected through the constructor. Because we marked the class with `@Component`, Spring finds it during component scanning and creates the bean for us.

We define the name of the topic, `helloworld.t`, as a constant so that it can be shared by the sender, the receiver and the test.

```java
package com.codenotfound.kafka.producer;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

@Component
public class Sender {

  public static final String HELLOWORLD_TOPIC = "helloworld.t";

  private static final Logger LOGGER = LoggerFactory.getLogger(Sender.class);

  private final KafkaTemplate<String, String> kafkaTemplate;

  public Sender(KafkaTemplate<String, String> kafkaTemplate) {
    this.kafkaTemplate = kafkaTemplate;
  }

  public void send(String payload) {
    LOGGER.info("sending payload='{}'", payload);
    kafkaTemplate.send(HELLOWORLD_TOPIC, payload);
  }
}
```

## Create a Spring Kafka Message Consumer

Like with any messaging-based application, you need to create a receiver that will handle the published messages. The `Receiver` is nothing more than a simple POJO that defines a method for receiving messages. In the below example we named the method `receive()`, but you can name it anything you like.

The `@KafkaListener` annotation creates a `ConcurrentMessageListenerContainer` message listener container behind the scenes for each annotated method. Spring Boot provides the listener container factory it needs, so there is nothing else to configure. The `topics` attribute specifies the topic to listen to.

For test purposes, we also add a `CountDownLatch`. This allows the POJO to signal that a message is received. This is something you are not likely to implement in a production application.

```java
package com.codenotfound.kafka.consumer;

import java.util.concurrent.CountDownLatch;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

import com.codenotfound.kafka.producer.Sender;

@Component
public class Receiver {

  private static final Logger LOGGER = LoggerFactory.getLogger(Receiver.class);

  private final CountDownLatch latch = new CountDownLatch(1);

  public CountDownLatch getLatch() {
    return latch;
  }

  @KafkaListener(topics = Sender.HELLOWORLD_TOPIC)
  public void receive(String payload) {
    LOGGER.info("received payload='{}'", payload);
    latch.countDown();
  }
}
```

## Testing the Spring Kafka Template & Listener

A basic `SpringKafkaApplicationTest` is provided to verify that we are able to send and receive a message to and from Apache Kafka. It contains a `testReceive()` test case that uses the `Sender` bean to send a message to the `helloworld.t` topic on the Kafka bus.

We then wait (for a maximum of 10 seconds) for the `CountDownLatch` of the `Receiver` to be lowered from 1 to 0, as this indicates that a message was processed by the `receive()` method.

An embedded Kafka broker is started by using the `@EmbeddedKafka` annotation. This broker runs in KRaft mode, so there is no ZooKeeper involved, and nothing needs to be installed on your system.

As the embedded broker is started on a random port, we set the `bootstrapServersProperty` attribute to `spring.kafka.bootstrap-servers`. This makes the embedded broker overwrite that property with its actual address, so the `KafkaTemplate` and the listener connect to the right broker without any test-specific configuration file.

```java
package com.codenotfound.kafka;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.concurrent.TimeUnit;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.kafka.test.context.EmbeddedKafka;

import com.codenotfound.kafka.consumer.Receiver;
import com.codenotfound.kafka.producer.Sender;

@SpringBootTest
@EmbeddedKafka(partitions = 1, topics = Sender.HELLOWORLD_TOPIC,
    bootstrapServersProperty = "spring.kafka.bootstrap-servers")
class SpringKafkaApplicationTest {

  @Autowired
  private Receiver receiver;

  @Autowired
  private Sender sender;

  @Test
  void testReceive() throws Exception {
    sender.send("Hello Spring Kafka!");

    assertThat(receiver.getLatch().await(10, TimeUnit.SECONDS)).isTrue();
  }
}
```

> [!NOTE]
> The test can also be executed against a real Kafka broker. Start a broker that listens on `localhost:9092`, comment out the `@EmbeddedKafka` annotation, and the application will connect to the `bootstrap-servers` address from `application.yml`. See the [Apache Kafka quickstart](https://kafka.apache.org/quickstart) to start a local broker.

In order to run the above test case, open a command prompt in the project root folder and execute the following command (on Windows, use `mvnw` instead of `./mvnw`):

```bash
./mvnw test
```

The result is a successful build during which a Hello World message is sent and received using Kafka.

```text
  .   ____          _            __ _ _
 /\\ / ___'_ __ _ _(_)_ __  __ _ \ \ \ \
( ( )\___ | '_ | '_| | '_ \/ _` | \ \ \ \
 \\/  ___)| |_)| | | | | || (_| |  ) ) ) )
  '  |____| .__|_| |_|_| |_\__, | / / / /
 =========|_|==============|___/=/_/_/_/
 :: Spring Boot ::                (v4.2.1)

2026-12-14T19:21:14.650+01:00  INFO 19652 --- [           main] c.c.kafka.SpringKafkaApplicationTest     : Started SpringKafkaApplicationTest in 2.437 seconds (process running for 3.315)
2026-12-14T19:21:15.188+01:00  INFO 19652 --- [           main] com.codenotfound.kafka.producer.Sender   : sending payload='Hello Spring Kafka!'
2026-12-14T19:21:15.360+01:00  INFO 19652 --- [ntainer#0-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received payload='Hello Spring Kafka!'
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.396 s -- in com.codenotfound.kafka.SpringKafkaApplicationTest
[INFO]
[INFO] Results:
[INFO]
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0
[INFO]
[INFO] BUILD SUCCESS
```

> [!NOTE]
> On Windows, a message about failing to close the embedded Kafka cluster can appear at the end, because Windows will not delete a temporary file that is still locked. It does not affect the test result.

In this getting started tutorial you learned how to create a Spring Kafka template and Spring Kafka listener to send and receive messages, and how to test them with an embedded Kafka broker.

If you found this sample useful or have a question you would like to ask, [open an issue or start a discussion on GitHub](https://github.com/code-not-found/spring-kafka/issues).
