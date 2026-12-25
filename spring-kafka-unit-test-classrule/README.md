# Spring Kafka Embedded Unit Test Example

_This tutorial is also on [codenotfound.com](https://codenotfound.com/blog/spring-kafka-unit-test-classrule/)._

This guide walks you through the process of testing a Spring Kafka producer and consumer with the utilities in `spring-kafka-test`. The tests start an embedded Kafka broker, so they run without an external Kafka installation.

## What You Will Build

You will build two test classes for the sender and receiver of the [Spring Kafka Hello World example](../spring-kafka-hello-world/README.md). The first checks that the `Sender` publishes a message to a topic. The second checks that the `Receiver` consumes a message from a topic.

## What You Need

* About 10 minutes to read
* A favorite text editor or IDE
* A JDK, version 17 or later. The example uses Java 25.
* Nothing else: the Maven wrapper downloads Maven for you, and the tests start their own Kafka broker, so you don't need to install Maven, Kafka or Docker.

> [!TIP]
> If you want to learn more about Spring Kafka, head over to the [Spring Kafka tutorials page](../README.md).

> [!NOTE]
> This folder is still called `spring-kafka-unit-test-classrule` because the first version of this tutorial used the JUnit 4 `@ClassRule` to start the embedded broker. That rule no longer exists in this form. The tutorial now uses the `@EmbeddedKafka` annotation with JUnit 5.

## What is Spring Kafka Test?

The [Spring Kafka project](https://spring.io/projects/spring-kafka) comes with a `spring-kafka-test` JAR that contains a number of [useful utilities](https://docs.spring.io/spring-kafka/reference/testing.html) to assist you with your application testing.

These include an embedded Kafka broker, some static methods to set up consumers and producers, and utility methods to fetch results. Let's demonstrate how these test utilities can be used with a code sample.

We will start from the [Spring Kafka Hello World example](../spring-kafka-hello-world/README.md) in which we created a consumer and producer using Spring Kafka, Spring Boot, and Maven.

A dedicated test case for the producer shows how to check that messages are being sent. A second test case verifies that messages are received.

## General Project Overview

Tools used:

* Spring Kafka 4.2 (managed by Spring Boot)
* Spring Boot 4.2
* Java 25
* Maven 3.10 (provided by the Maven wrapper)

The project has the following directory structure:

```text
spring-kafka-unit-test-classrule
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
            ├── consumer
            │   └── SpringKafkaReceiverTest.java
            └── producer
                └── SpringKafkaSenderTest.java
```

## Maven Setup

Make sure the `spring-boot-starter-kafka-test` dependency is included in the Maven POM file, together with the `spring-boot-starter-kafka` dependency. The test starter brings in `spring-kafka-test` (which contains the embedded broker and the test utilities) as well as JUnit, AssertJ and Mockito.

The project is set up exactly like in the [Spring Kafka Hello World example](../spring-kafka-hello-world/README.md), which also explains how to generate it with Spring Initializr and how to use the Maven wrapper and a different Java version.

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
  <artifactId>spring-kafka-unit-test-classrule</artifactId>
  <version>0.0.1-SNAPSHOT</version>

  <name>spring-kafka-unit-test-classrule</name>
  <description>Spring Kafka Embedded Unit Test Example</description>
  <url>https://github.com/code-not-found/spring-kafka/tree/master/spring-kafka-unit-test-classrule</url>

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

The message consumer and producer classes are the same as in the Hello World example, apart from the topic names (`sender.t` and `receiver.t`), so we won't go into detail explaining them. Spring Boot auto-configures Spring Kafka based on the properties in `src/main/resources/application.yml`:

```yaml
spring:
  kafka:
    # list of host:port pairs used for establishing the initial connections to the Kafka cluster
    bootstrap-servers: localhost:9092
    consumer:
      # allows a pool of processes to divide the work of consuming and processing records
      group-id: receiver

logging:
  level:
    root: WARN
    com.codenotfound: DEBUG
    org.apache.kafka.test.TestUtils: "OFF"
```

## Unit Testing with an Embedded Kafka

`spring-kafka-test` includes an embedded Kafka broker that is started by adding the `@EmbeddedKafka` annotation to a test class. The broker runs in KRaft mode (so there is no ZooKeeper involved), listens on a random port, is started before the test class runs, and is stopped once its test cases are finished.

The annotation takes as attributes the number of partitions and the topics that need to be created on the broker. The below snippet shows how the embedded Kafka broker is defined in each test class.

<!-- readme-check: skip -->
```java
@EmbeddedKafka(partitions = 1, topics = "topic",
    bootstrapServersProperty = "spring.kafka.bootstrap-servers")
```

> [!IMPORTANT]
> Always pass the topics to the embedded Kafka broker. This makes sure that the topics are not auto-created and are present when the `MessageListener` connects.

As the embedded broker is started on a random port, we can't use the fixed value from the `src/main/resources/application.yml` properties file. The `bootstrapServersProperty` attribute solves this: the broker assigns its actual address to the property we name here. By naming `spring.kafka.bootstrap-servers`, the Spring Boot auto-configured `KafkaTemplate` and listener containers automatically connect to the embedded broker. There is no need for a separate test properties file.

The broker is also registered as an `EmbeddedKafkaBroker` bean, so we can `@Autowired` it in the test class. We use it to create the consumer and producer properties that point to the embedded broker.

> [!NOTE]
> Every test class below has its own `@EmbeddedKafka` configuration. Spring therefore creates a separate application context, and with it a separate embedded broker with its own random port, for each test class. This way each `Sender` and `Receiver` bean is connected to the right broker. Older versions of this tutorial needed `@DirtiesContext` for that.

## Testing the Producer

In the `SpringKafkaSenderTest` test case, we test the `Sender` by sending a message to the `sender.t` topic. We verify whether the sending works by setting up a _test-listener_ on the topic. All the setup is done before each test case runs using the `@BeforeEach` annotation.

For creating the needed consumer properties, the static `consumerProps()` method provided by `KafkaTestUtils` is used. It takes the embedded broker, the consumer group and whether to enable auto commit. We then create a `DefaultKafkaConsumerFactory` and `ContainerProperties`, which contain the runtime properties (in this case the topic name) for the listener container. Both are then passed to the `KafkaMessageListenerContainer` constructor.

Received messages need to be stored somewhere. In this example, a thread-safe `BlockingQueue` is used. We create a `MessageListener` and in its `onMessage()` method (a lambda here) we add the received message to the `BlockingQueue`.

The listener is started by starting the container. To avoid sending a message before the container has been assigned the required number of partitions, we use the `waitForAssignment()` method of the `ContainerTestUtils` helper class.

The actual test consists of sending a greeting and asserting that the received value is the same as the one that was sent.

The Spring Kafka Test JAR ships with [AssertJ conditions](https://docs.spring.io/spring-kafka/reference/testing.html#assertj-conditions) that allow checking whether the key, value, partition or timestamp of a received message matches an expected value. They are static methods of the [`KafkaConditions`](https://docs.spring.io/spring-kafka/api/org/springframework/kafka/test/assertj/KafkaConditions.html) class: `key()`, `value()`, `keyValue()`, `partition()` and `timestamp()`. In the below test we use them to check the value and the key of the received message. As we did not set a key when sending, we expect it to be `null`.

```java
package com.codenotfound.kafka.producer;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.kafka.test.assertj.KafkaConditions.key;
import static org.springframework.kafka.test.assertj.KafkaConditions.value;

import java.util.Map;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;

import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.kafka.core.DefaultKafkaConsumerFactory;
import org.springframework.kafka.listener.ContainerProperties;
import org.springframework.kafka.listener.KafkaMessageListenerContainer;
import org.springframework.kafka.listener.MessageListener;
import org.springframework.kafka.test.EmbeddedKafkaBroker;
import org.springframework.kafka.test.context.EmbeddedKafka;
import org.springframework.kafka.test.utils.ContainerTestUtils;
import org.springframework.kafka.test.utils.KafkaTestUtils;

@SpringBootTest
@EmbeddedKafka(partitions = 1, topics = Sender.SENDER_TOPIC,
    bootstrapServersProperty = "spring.kafka.bootstrap-servers")
class SpringKafkaSenderTest {

  private static final Logger LOGGER =
      LoggerFactory.getLogger(SpringKafkaSenderTest.class);

  @Autowired
  private Sender sender;

  @Autowired
  private EmbeddedKafkaBroker embeddedKafka;

  private KafkaMessageListenerContainer<String, String> container;

  private BlockingQueue<ConsumerRecord<String, String>> records;

  @BeforeEach
  void setUp() {
    // set up the Kafka consumer properties
    Map<String, Object> consumerProperties =
        KafkaTestUtils.consumerProps(embeddedKafka, "sender", false);

    // create a Kafka consumer factory
    DefaultKafkaConsumerFactory<String, String> consumerFactory =
        new DefaultKafkaConsumerFactory<>(consumerProperties);

    // set the topic that needs to be consumed
    ContainerProperties containerProperties =
        new ContainerProperties(Sender.SENDER_TOPIC);

    // create a Kafka MessageListenerContainer
    container = new KafkaMessageListenerContainer<>(consumerFactory,
        containerProperties);

    // create a thread safe queue to store the received message
    records = new LinkedBlockingQueue<>();

    // setup a Kafka message listener
    container.setupMessageListener(
        (MessageListener<String, String>) record -> {
          LOGGER.debug("test-listener received message='{}'",
              record.toString());
          records.add(record);
        });

    // start the container and underlying message listener
    container.start();

    // wait until the container has the required number of assigned partitions
    ContainerTestUtils.waitForAssignment(container,
        embeddedKafka.getPartitionsPerTopic());
  }

  @AfterEach
  void tearDown() {
    // stop the container
    container.stop();
  }

  @Test
  void testSend() throws InterruptedException {
    // send the message
    String greeting = "Hello Spring Kafka Sender!";
    sender.send(greeting);

    // check that the message was received
    ConsumerRecord<String, String> received =
        records.poll(10, TimeUnit.SECONDS);

    // AssertJ Conditions to check the value and the key
    assertThat(received).has(value(greeting));
    assertThat(received).has(key(null));
  }
}
```

## Testing the Consumer

The second `SpringKafkaReceiverTest` test class focuses on the `Receiver`, which listens to the `receiver.t` topic. To check that it works correctly, we use a _test-template_ to send a message to this topic. All setup is done before each test case runs using the `@BeforeEach` annotation.

The producer properties are created using the static `producerProps()` method provided by `KafkaTestUtils`, which takes the embedded broker. These properties are then used to create a `DefaultKafkaProducerFactory`, which is in turn used to create a `KafkaTemplate`. Finally, we set the default topic that the template uses to `receiver.t`.

We need to ensure that the `Receiver` is initialized before sending the test message. For this we use the `waitForAssignment()` method of `ContainerTestUtils`. The link to the message listener container is acquired by auto-wiring the `KafkaListenerEndpointRegistry`, which manages the lifecycle of the listener containers that are not created manually.

In the test, we send a greeting and check that the message was received by asserting that the latch of the `Receiver` was lowered to zero within 10 seconds.

```java
package com.codenotfound.kafka.consumer;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.Map;
import java.util.concurrent.TimeUnit;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.kafka.config.KafkaListenerEndpointRegistry;
import org.springframework.kafka.core.DefaultKafkaProducerFactory;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.core.ProducerFactory;
import org.springframework.kafka.listener.MessageListenerContainer;
import org.springframework.kafka.test.EmbeddedKafkaBroker;
import org.springframework.kafka.test.context.EmbeddedKafka;
import org.springframework.kafka.test.utils.ContainerTestUtils;
import org.springframework.kafka.test.utils.KafkaTestUtils;

@SpringBootTest
@EmbeddedKafka(partitions = 1, topics = Receiver.RECEIVER_TOPIC,
    bootstrapServersProperty = "spring.kafka.bootstrap-servers")
class SpringKafkaReceiverTest {

  private static final Logger LOGGER =
      LoggerFactory.getLogger(SpringKafkaReceiverTest.class);

  @Autowired
  private Receiver receiver;

  @Autowired
  private EmbeddedKafkaBroker embeddedKafka;

  @Autowired
  private KafkaListenerEndpointRegistry kafkaListenerEndpointRegistry;

  private KafkaTemplate<String, String> template;

  @BeforeEach
  void setUp() {
    // set up the Kafka producer properties
    Map<String, Object> producerProperties =
        KafkaTestUtils.producerProps(embeddedKafka);

    // create a Kafka producer factory
    ProducerFactory<String, String> producerFactory =
        new DefaultKafkaProducerFactory<>(producerProperties);

    // create a Kafka template
    template = new KafkaTemplate<>(producerFactory);
    // set the default topic to send to
    template.setDefaultTopic(Receiver.RECEIVER_TOPIC);

    // wait until the partitions are assigned
    for (MessageListenerContainer messageListenerContainer : kafkaListenerEndpointRegistry
        .getListenerContainers()) {
      ContainerTestUtils.waitForAssignment(messageListenerContainer,
          embeddedKafka.getPartitionsPerTopic());
    }
  }

  @Test
  void testReceive() throws Exception {
    // send the message
    String greeting = "Hello Spring Kafka Receiver!";
    template.sendDefault(greeting);
    LOGGER.debug("test-sender sent message='{}'", greeting);

    // check that the message was received
    assertThat(receiver.getLatch().await(10, TimeUnit.SECONDS)).isTrue();
  }
}
```

## Running the Test Cases

Let's run the above test cases by opening a command prompt in the project root folder and executing the following command (on Windows, use `mvnw` instead of `./mvnw`):

```bash
./mvnw test
```

Maven will download the needed dependencies, compile the code and run the test cases. The result should be a successful build during which the following logs are generated:

```text
2026-12-14T19:38:12.316+01:00 DEBUG 13724 --- [           main] c.c.k.consumer.SpringKafkaReceiverTest   : test-sender sent message='Hello Spring Kafka Receiver!'
2026-12-14T19:38:12.448+01:00  INFO 13724 --- [ntainer#0-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received payload='Hello Spring Kafka Receiver!'
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.714 s -- in com.codenotfound.kafka.consumer.SpringKafkaReceiverTest
2026-12-14T19:38:14.201+01:00  INFO 13724 --- [           main] com.codenotfound.kafka.producer.Sender   : sending payload='Hello Spring Kafka Sender!'
2026-12-14T19:38:14.315+01:00 DEBUG 13724 --- [BeanNameSet-C-1] c.c.k.producer.SpringKafkaSenderTest     : test-listener received message='ConsumerRecord(topic = sender.t, partition = 0, leaderEpoch = 0, offset = 0, CreateTime = 1797273494207, deliveryCount = null, serialized key size = -1, serialized value size = 26, headers = RecordHeaders(headers = [], isReadOnly = false), key = null, value = Hello Spring Kafka Sender!)'
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.262 s -- in com.codenotfound.kafka.producer.SpringKafkaSenderTest
[INFO]
[INFO] Results:
[INFO]
[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0
[INFO]
[INFO] BUILD SUCCESS
```

> [!NOTE]
> On Windows, an `ERROR ... Failed to close embedded Kafka cluster` with an `AccessDeniedException` can appear when the embedded broker shuts down, because Windows will not delete a temporary file that is still locked. It does not affect the test result.

This concludes our example in which we test sending and receiving with Spring Kafka by starting an embedded Kafka broker.

If you found this sample useful or have a question you would like to ask, [open an issue or start a discussion on GitHub](https://github.com/code-not-found/spring-kafka/issues).
