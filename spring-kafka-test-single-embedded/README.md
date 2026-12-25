# Spring Kafka Single Embedded Broker for Multiple Tests

_This tutorial is also on [codenotfound.com](https://codenotfound.com/blog/spring-kafka-test-single-embedded/)._

This guide walks you through the process of starting **one embedded Kafka broker for your whole test run** and sharing it between all your test classes. Starting a broker for every test class is slow, and a shared broker makes a growing test suite noticeably faster.

## What You Will Build

You will build two test classes, one for a sender and one for a receiver, that both connect to the same embedded Kafka broker. The broker is switched on and configured in a properties file, so the test classes don't need an `@EmbeddedKafka` annotation.

## What You Need

* About 12 minutes to read
* A favorite text editor or IDE
* A JDK, version 17 or later. The example uses Java 25.
* Nothing else: the Maven wrapper downloads Maven for you, and the tests start their own Kafka broker, so you don't need to install Maven, Kafka or Docker.

> [!TIP]
> If you want to learn more about Spring Kafka, head over to the [Spring Kafka tutorials page](../README.md).

## What is a Global Embedded Kafka Broker?

In the [previous tutorial](../spring-kafka-unit-test-classrule/README.md) every test class started its own embedded broker with the `@EmbeddedKafka` annotation. That is simple and gives each test class a clean broker, but starting a broker takes time, and that adds up as your test suite grows.

`spring-kafka-test` can also start **a single broker for the entire test run**. It does this with a JUnit Platform `TestExecutionListener`: the broker starts before the first test class runs and stops after the last test class has finished. The broker's address is made available in the `spring.embedded.kafka.brokers` system property, so every test class can connect to it.

The listener is part of `spring-kafka-test`. Once it is on the classpath, it only needs to be switched on and configured with a `junit-platform.properties` file.

## General Project Overview

Tools used:

* Spring Kafka 4.2 (managed by Spring Boot)
* Spring Boot 4.2
* Java 25
* Maven 3.10 (provided by the Maven wrapper)

The project has the following directory structure:

```text
spring-kafka-test-single-embedded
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
        ├── java/com/codenotfound/kafka
        │   ├── consumer
        │   │   └── SpringKafkaReceiverTest.java
        │   └── producer
        │       └── SpringKafkaSenderTest.java
        └── resources
            └── junit-platform.properties
```

## Maven Setup

The project is set up exactly like the [Spring Kafka Hello World example](../spring-kafka-hello-world/README.md), which also explains how to generate it with Spring Initializr and how to use the Maven wrapper and a different Java version.

The only dependencies we need are `spring-boot-starter-kafka` and, in test scope, `spring-boot-starter-kafka-test`. The test starter brings in `spring-kafka-test` (with the embedded broker and the listener) as well as JUnit, AssertJ and Mockito.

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
  <artifactId>spring-kafka-test-single-embedded</artifactId>
  <version>0.0.1-SNAPSHOT</version>

  <name>spring-kafka-test-single-embedded</name>
  <description>Spring Kafka Single Embedded Broker for Multiple Tests</description>
  <url>https://github.com/code-not-found/spring-kafka/tree/master/spring-kafka-test-single-embedded</url>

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

## The Application to Test

The application is the sender and receiver from the Hello World example, with a few small differences. Spring Boot auto-configures Spring Kafka from the `spring.kafka` properties in `src/main/resources/application.yml`:

```yaml
spring:
  kafka:
    # list of host:port pairs used for establishing the initial connections to the Kafka cluster
    bootstrap-servers: localhost:9092
    consumer:
      # allows a pool of processes to divide the work of consuming and processing records
      group-id: receiver
      # automatically reset the offset to the earliest offset
      auto-offset-reset: earliest

topic:
  receiver: receiver.t

logging:
  level:
    root: WARN
    com.codenotfound: DEBUG
```

The `Sender` sends a message to a topic that is passed as a parameter:

```java
package com.codenotfound.kafka.producer;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

@Component
public class Sender {

  private static final Logger LOGGER = LoggerFactory.getLogger(Sender.class);

  private final KafkaTemplate<String, String> kafkaTemplate;

  public Sender(KafkaTemplate<String, String> kafkaTemplate) {
    this.kafkaTemplate = kafkaTemplate;
  }

  public void send(String topic, String data) {
    LOGGER.info("sending data='{}' to topic='{}'", data, topic);
    kafkaTemplate.send(topic, data);
  }
}
```

The `Receiver` listens to the `receiver.t` topic and lowers a `CountDownLatch` when a message arrives, so a test can wait for it. It has one addition compared to the Hello World example: a `resetLatch()` method. This is needed because **the Spring application context is cached and shared between test classes**. A latch that has already been lowered by one test class would make the next test class succeed without receiving anything. Resetting the latch before each test avoids that.

```java
package com.codenotfound.kafka.consumer;

import java.util.concurrent.CountDownLatch;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

@Component
public class Receiver {

  private static final Logger LOGGER = LoggerFactory.getLogger(Receiver.class);

  private volatile CountDownLatch latch = new CountDownLatch(1);

  public CountDownLatch getLatch() {
    return latch;
  }

  // lets a test start with a fresh latch, the bean is shared by all test classes
  public void resetLatch() {
    latch = new CountDownLatch(1);
  }

  @KafkaListener(topics = "${topic.receiver}")
  public void receive(String message) {
    LOGGER.info("received message='{}'", message);
    latch.countDown();
  }
}
```

## Starting a Single Embedded Kafka Broker

The global embedded broker is configured in a `junit-platform.properties` file in `src/test/resources`:

```properties
# start one embedded Kafka broker before the first test class runs and
# stop it after the last test class has finished
spring.kafka.global.embedded.enabled=true
spring.kafka.embedded.count=1
spring.kafka.embedded.partitions=1
spring.kafka.embedded.topics=sender.t,receiver.t
```

The properties have the following meaning:

* `spring.kafka.global.embedded.enabled` switches the global broker on. Without it, nothing is started.
* `spring.kafka.embedded.count` is the number of brokers to start.
* `spring.kafka.embedded.partitions` is the number of partitions of each topic.
* `spring.kafka.embedded.topics` is a comma-separated list of the topics that are created on the broker.

> [!IMPORTANT]
> Always pass the topics to the embedded broker. This makes sure that the topics are present when the `MessageListener` connects.

> [!NOTE]
> The broker is started once per JVM. Maven Surefire runs all test classes in a single JVM by default, so they share one broker. If you configure Surefire to start a new JVM for every test class (`reuseForks=false`), every JVM starts its own broker.

## Connecting the Application to the Broker

As the broker listens on a random port, we can't use the fixed address from `application.yml`. The listener publishes the real address in the `spring.embedded.kafka.brokers` system property. We assign its value to `spring.kafka.bootstrap-servers` for our test classes using the `properties` attribute of `@SpringBootTest`:

```java
@SpringBootTest(properties = "spring.kafka.bootstrap-servers=${spring.embedded.kafka.brokers}")
```

> [!NOTE]
> You may wonder why we don't create a separate `application.yml` in `src/test/resources`. A file with the same name in the test resources replaces the one in `src/main/resources` instead of adding to it, and we would lose our other properties.

## Testing the Producer

The `SpringKafkaSenderTest` test class tests the `Sender` by sending a message to the `sender.t` topic. We verify that the message was sent by setting up a _test-listener_ on that topic. All the setup is done before each test case runs using the `@BeforeEach` annotation.

For creating the needed consumer properties, the static `consumerProps()` method of `KafkaTestUtils` is used. We then create a `DefaultKafkaConsumerFactory` and a `ContainerProperties` object that holds the runtime properties (in this case the topic name) for the listener container. Both are passed to the `KafkaMessageListenerContainer` constructor.

Received messages need to be stored somewhere. In this example, a thread-safe `BlockingQueue` is used. The message listener, a lambda, adds every received message to the queue.

The listener is started by starting the container. To avoid sending a message before the container has been assigned the required partitions, we use the `waitForAssignment()` method of the `ContainerTestUtils` helper class.

The test itself sends a greeting and uses the AssertJ conditions `value()` and `key()` of Spring Kafka Test to check the value and key of the received message. As we did not set a key when sending, we expect it to be `null`.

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
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.kafka.core.DefaultKafkaConsumerFactory;
import org.springframework.kafka.listener.ContainerProperties;
import org.springframework.kafka.listener.KafkaMessageListenerContainer;
import org.springframework.kafka.listener.MessageListener;
import org.springframework.kafka.test.utils.ContainerTestUtils;
import org.springframework.kafka.test.utils.KafkaTestUtils;

// the address of the embedded Kafka broker that is shared by all the test classes
@SpringBootTest(properties = "spring.kafka.bootstrap-servers=${spring.embedded.kafka.brokers}")
class SpringKafkaSenderTest {

  private static final Logger LOGGER =
      LoggerFactory.getLogger(SpringKafkaSenderTest.class);

  private static final String SENDER_TOPIC = "sender.t";

  // the number of partitions of the topic as configured in junit-platform.properties
  private static final int PARTITIONS = 1;

  @Value("${spring.kafka.bootstrap-servers}")
  private String bootstrapServers;

  @Autowired
  private Sender sender;

  private KafkaMessageListenerContainer<String, String> container;

  private BlockingQueue<ConsumerRecord<String, String>> records;

  @BeforeEach
  void setUp() {
    LOGGER.info("using the embedded Kafka broker at '{}'", bootstrapServers);

    // set up the Kafka consumer properties
    Map<String, Object> consumerProperties =
        KafkaTestUtils.consumerProps(bootstrapServers, "sender", false);

    // create a Kafka consumer factory
    DefaultKafkaConsumerFactory<String, String> consumerFactory =
        new DefaultKafkaConsumerFactory<>(consumerProperties);

    // set the topic that needs to be consumed
    ContainerProperties containerProperties =
        new ContainerProperties(SENDER_TOPIC);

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
    ContainerTestUtils.waitForAssignment(container, PARTITIONS);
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
    sender.send(SENDER_TOPIC, greeting);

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

The `SpringKafkaReceiverTest` test class focuses on the `Receiver`, which listens to the `receiver.t` topic. To check that it works, we use a _test-template_ to send a message to this topic. The producer properties are created with the static `producerProps()` method of `KafkaTestUtils`. They are used to create a `DefaultKafkaProducerFactory`, which in turn creates a `KafkaTemplate` with `receiver.t` as default topic.

We need to make sure that the `Receiver` is ready before we send the test message. For this we use the `waitForAssignment()` method of `ContainerTestUtils`. The listener container is found by autowiring the `KafkaListenerEndpointRegistry`, which manages the lifecycle of the listener containers that are not created manually. Finally, we reset the latch of the shared `Receiver`.

In the test, we send a greeting and check that the message was received by asserting that the latch was lowered within 10 seconds.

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
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.kafka.config.KafkaListenerEndpointRegistry;
import org.springframework.kafka.core.DefaultKafkaProducerFactory;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.core.ProducerFactory;
import org.springframework.kafka.listener.MessageListenerContainer;
import org.springframework.kafka.test.utils.ContainerTestUtils;
import org.springframework.kafka.test.utils.KafkaTestUtils;

// the address of the embedded Kafka broker that is shared by all the test classes
@SpringBootTest(properties = "spring.kafka.bootstrap-servers=${spring.embedded.kafka.brokers}")
class SpringKafkaReceiverTest {

  private static final Logger LOGGER =
      LoggerFactory.getLogger(SpringKafkaReceiverTest.class);

  private static final String RECEIVER_TOPIC = "receiver.t";

  // the number of partitions of the topic as configured in junit-platform.properties
  private static final int PARTITIONS = 1;

  @Value("${spring.kafka.bootstrap-servers}")
  private String bootstrapServers;

  @Autowired
  private Receiver receiver;

  @Autowired
  private KafkaListenerEndpointRegistry kafkaListenerEndpointRegistry;

  private KafkaTemplate<String, String> template;

  @BeforeEach
  void setUp() {
    LOGGER.info("using the embedded Kafka broker at '{}'", bootstrapServers);

    // set up the Kafka producer properties
    Map<String, Object> producerProperties =
        KafkaTestUtils.producerProps(bootstrapServers);

    // create a Kafka producer factory
    ProducerFactory<String, String> producerFactory =
        new DefaultKafkaProducerFactory<>(producerProperties);

    // create a Kafka template
    template = new KafkaTemplate<>(producerFactory);
    // set the default topic to send to
    template.setDefaultTopic(RECEIVER_TOPIC);

    // wait until the partitions are assigned
    for (MessageListenerContainer messageListenerContainer : kafkaListenerEndpointRegistry
        .getListenerContainers()) {
      ContainerTestUtils.waitForAssignment(messageListenerContainer,
          PARTITIONS);
    }

    // the Receiver bean is shared with the other test classes
    receiver.resetLatch();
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

Let's run the test cases by opening a command prompt in the project root folder and executing the following command (on Windows, use `mvnw` instead of `./mvnw`):

```bash
./mvnw test
```

The result is a successful build. In the logs you can see that **the embedded broker is started only once** and that both test classes connect to the same address:

```text
20:17:15.062 [main] INFO org.springframework.kafka.test.junit.GlobalEmbeddedKafkaTestExecutionListener -- Started global Embedded Kafka on: localhost:60404
2026-12-14T20:17:16.366+01:00  INFO 12924 --- [           main] c.c.k.consumer.SpringKafkaReceiverTest   : using the embedded Kafka broker at 'localhost:60404'
2026-12-14T20:17:16.633+01:00  INFO 12924 --- [ntainer#0-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received message='Hello Spring Kafka Receiver!'
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.573 s -- in com.codenotfound.kafka.consumer.SpringKafkaReceiverTest
2026-12-14T20:17:16.680+01:00  INFO 12924 --- [           main] c.c.k.producer.SpringKafkaSenderTest     : using the embedded Kafka broker at 'localhost:60404'
2026-12-14T20:17:16.788+01:00  INFO 12924 --- [           main] com.codenotfound.kafka.producer.Sender   : sending data='Hello Spring Kafka Sender!' to topic='sender.t'
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.644 s -- in com.codenotfound.kafka.producer.SpringKafkaSenderTest
[INFO]
[INFO] Results:
[INFO]
[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0
[INFO]
[INFO] BUILD SUCCESS
```

Notice that the second test class needed only 0.6 seconds, because the broker was already running.

> [!NOTE]
> On Windows, a message about failing to shut down the embedded Kafka cluster cleanly can appear at the very end, because Windows will not delete a temporary file that is still locked. It does not affect the test result.

## One Broker, Shared State

A shared broker is faster, but it also means that **the tests share its state**. Topics and messages that one test class leaves behind are still there for the next one. A few habits keep your tests reliable:

* Don't assume a topic is empty. Use a different topic, or a different consumer group, per test class when it matters.
* Wait for the partition assignment before you send, as we did above.
* Reset any state that lives in shared beans, like the latch of the `Receiver`.

If you need a guaranteed clean broker for a specific test class, use `@EmbeddedKafka` on that class instead, as shown in the [previous tutorial](../spring-kafka-unit-test-classrule/README.md).

This concludes our example in which we share a single embedded Kafka broker between multiple test classes.

If you found this sample useful or have a question you would like to ask, [open an issue or start a discussion on GitHub](https://github.com/code-not-found/spring-kafka/issues).
