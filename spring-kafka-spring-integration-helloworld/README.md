# Spring Kafka Spring Integration Example

_This tutorial is also on [codenotfound.com](https://codenotfound.com/blog/spring-kafka-spring-integration-helloworld/)._

This guide walks you through the process of sending messages to and receiving messages from [Apache Kafka](https://kafka.apache.org/) with [Spring Integration](https://spring.io/projects/spring-integration), Spring Kafka, Spring Boot and Maven. Spring Integration extends the Spring programming model to support the well-known [Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/). Its [Kafka support](https://docs.spring.io/spring-integration/reference/kafka.html) provides inbound and outbound channel adapters that connect message channels to Kafka topics.

## What You Will Build

You will build an application that sends messages to a Spring Integration channel. An outbound channel adapter publishes them to a Kafka topic. An inbound channel adapter consumes them from that topic again and passes them to a second channel, where a handler receives them. A test sends 10 messages through this flow and checks that all of them arrive.

## What You Need

* About 8 minutes to read
* A favorite text editor or IDE
* A JDK, version 17 or later. The example uses Java 25.
* Nothing else: the Maven wrapper downloads Maven for you, and the test starts its own Kafka broker, so you don't need to install Maven, Kafka or Docker.

> [!TIP]
> If you want to learn more about Spring Kafka, head over to the [Spring Kafka tutorials page](../README.md).

## General Project Setup

Tools used:

* Spring Integration 7.2 (managed by Spring Boot)
* Spring Kafka 4.2 (managed by Spring Boot)
* Spring Boot 4.2
* Java 25
* Maven 3.10 (provided by the Maven wrapper)

We base the below example on the [Spring Kafka Hello World example](../spring-kafka-hello-world/README.md), which also explains how to generate the project with Spring Initializr and how to use the Maven wrapper. Compared to that example, the Maven POM file gets two extra dependencies: the `spring-boot-starter-integration` starter, which brings in Spring Integration, and `spring-integration-kafka` for the Kafka channel adapters. Spring Boot manages the version of both.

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
  <artifactId>spring-kafka-spring-integration-helloworld</artifactId>
  <version>0.0.1-SNAPSHOT</version>

  <name>spring-kafka-spring-integration-helloworld</name>
  <description>Spring Kafka Spring Integration Example</description>
  <url>https://github.com/code-not-found/spring-kafka/tree/master/spring-kafka-spring-integration-helloworld</url>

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
      <artifactId>spring-boot-starter-integration</artifactId>
    </dependency>
    <dependency>
      <groupId>org.springframework.integration</groupId>
      <artifactId>spring-integration-kafka</artifactId>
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

The `SpringKafkaIntegrationApplication` class takes care of the basic Spring Boot setup and allows launching the application.

```java
package com.codenotfound.kafka.integration;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class SpringKafkaIntegrationApplication {

  public static void main(String[] args) {
    SpringApplication.run(SpringKafkaIntegrationApplication.class, args);
  }
}
```

## Example Setup Overview

Spring Integration uses a **Message Channel** to pass information from one component to another. It is the "pipe" of a [pipes-and-filters architecture](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PipesAndFilters.html). A **Message Endpoint** is the "filter": it connects application code or an external system to a channel.

Spring Integration Kafka provides two endpoints that we use in this example:

* an **outbound channel adapter** (`KafkaProducerMessageHandler`) that subscribes to a channel and uses a `KafkaTemplate` to write every message it receives to a Kafka topic.
* a **message-driven channel adapter** (`KafkaMessageDrivenChannelAdapter`) that uses a Spring Kafka listener container to read from a Kafka topic and sends every record it gets to a channel.

We wire them together with the Spring Integration [Java DSL](https://docs.spring.io/spring-integration/reference/dsl.html), which describes an `IntegrationFlow` as a readable chain of steps. The example consists of two flows:

```mermaid
flowchart TD
    T([test]) -->|send| PC[producingChannel]
    PC --> OA[Kafka outbound<br/>channel adapter]
    OA --> K[(spring-integration.t)]
    K --> IA[Kafka message-driven<br/>channel adapter]
    IA --> CC[consumingChannel]
    CC --> H[CountDownLatchHandler]
```

## Spring Integration Kafka Producer Flow

The `producingChannel` is a `DirectChannel`, the default channel type: a point-to-point channel in which the sender's thread invokes the single subscriber. You can use any of the [message channels Spring Integration provides](https://docs.spring.io/spring-integration/reference/channel.html).

The `producingFlow` starts from that channel and hands every message to `Kafka.outboundChannelAdapter()`. We give it the topic to write to and a fixed `kafka-integration` message key to show that static values can be set directly on the adapter. Instead of a fixed topic, the topic can also be derived from an expression, by default from the `kafka_topic` message header.

The adapter needs a `KafkaTemplate`. Spring Boot auto-configures it from the `spring.kafka.producer.*` properties in `application.yml`, so we simply inject it. See the [Hello World example](../spring-kafka-hello-world/README.md) for details.

```java
package com.codenotfound.kafka.integration.channel;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.integration.channel.DirectChannel;
import org.springframework.integration.dsl.IntegrationFlow;
import org.springframework.integration.kafka.dsl.Kafka;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.messaging.MessageChannel;

@Configuration
public class ProducingChannelConfig {

  @Bean
  public MessageChannel producingChannel() {
    return new DirectChannel();
  }

  @Bean
  public IntegrationFlow producingFlow(KafkaTemplate<String, String> kafkaTemplate,
      @Value("${app.topic.spring-integration}") String topic) {
    return IntegrationFlow.from(producingChannel())
        .handle(Kafka.outboundChannelAdapter(kafkaTemplate).topic(topic)
            .messageKey("kafka-integration"))
        .get();
  }
}
```

## Spring Integration Kafka Consumer Flow

The `consumingFlow` starts from the `Kafka.messageDrivenChannelAdapter()`. We give it the auto-configured `ConsumerFactory` and the topic to subscribe to. The adapter creates and manages the Kafka listener container for us. Every record it reads is sent to the `consumingChannel`, to which our `CountDownLatchHandler` is subscribed.

```java
package com.codenotfound.kafka.integration.channel;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.integration.dsl.IntegrationFlow;
import org.springframework.integration.kafka.dsl.Kafka;
import org.springframework.kafka.core.ConsumerFactory;

@Configuration
public class ConsumingChannelConfig {

  @Bean
  public IntegrationFlow consumingFlow(ConsumerFactory<String, String> consumerFactory,
      @Value("${app.topic.spring-integration}") String topic,
      CountDownLatchHandler countDownLatchHandler) {
    return IntegrationFlow.from(Kafka.messageDrivenChannelAdapter(consumerFactory, topic))
        .channel("consumingChannel")
        .handle(countDownLatchHandler)
        .get();
  }
}
```

The `CountDownLatchHandler` is a plain `MessageHandler` that logs the message payload and lowers a `CountDownLatch`, which lets the test wait until all ten messages have arrived.

```java
package com.codenotfound.kafka.integration.channel;

import java.util.concurrent.CountDownLatch;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.messaging.Message;
import org.springframework.messaging.MessageHandler;
import org.springframework.stereotype.Component;

@Component
public class CountDownLatchHandler implements MessageHandler {

  private static final Logger LOGGER = LoggerFactory.getLogger(CountDownLatchHandler.class);

  private final CountDownLatch latch = new CountDownLatch(10);

  public CountDownLatch getLatch() {
    return latch;
  }

  @Override
  public void handleMessage(Message<?> message) {
    LOGGER.info("received message='{}'", message.getPayload());
    latch.countDown();
  }
}
```

Everything else comes from `application.yml`. The topic name is our own `app.topic.spring-integration` property, the rest are Spring Boot's `spring.kafka.*` properties. We set a `linger.ms` of 1 millisecond so that the producer waits briefly and can batch up messages.

```yaml
spring:
  kafka:
    # list of host:port pairs used for establishing the initial connections to the Kafka cluster
    bootstrap-servers: localhost:9092
    producer:
      key-serializer: org.apache.kafka.common.serialization.StringSerializer
      value-serializer: org.apache.kafka.common.serialization.StringSerializer
      properties:
        # introduce a delay on the send to allow more messages to accumulate
        linger.ms: 1
    consumer:
      # allows a pool of processes to divide the work of consuming and processing records
      group-id: spring-integration
      # automatically reset the offset to the earliest offset
      auto-offset-reset: earliest
      key-deserializer: org.apache.kafka.common.serialization.StringDeserializer
      value-deserializer: org.apache.kafka.common.serialization.StringDeserializer

app:
  topic:
    spring-integration: spring-integration.t

logging:
  level:
    root: WARN
    com.codenotfound: INFO
```

## Test Sending and Receiving Messages

The `SpringKafkaIntegrationApplicationTest` starts an [embedded Kafka broker](../spring-kafka-unit-test-classrule/README.md) with the `@EmbeddedKafka` annotation, sends ten messages to the `producingChannel` and then waits for the `CountDownLatchHandler` to have received them all.

```java
package com.codenotfound.kafka.integration;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.concurrent.TimeUnit;

import org.junit.jupiter.api.Test;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.kafka.test.context.EmbeddedKafka;
import org.springframework.messaging.MessageChannel;
import org.springframework.messaging.support.GenericMessage;

import com.codenotfound.kafka.integration.channel.CountDownLatchHandler;

@SpringBootTest
@EmbeddedKafka(partitions = 1, topics = "spring-integration.t",
    bootstrapServersProperty = "spring.kafka.bootstrap-servers")
class SpringKafkaIntegrationApplicationTest {

  private static final Logger LOGGER =
      LoggerFactory.getLogger(SpringKafkaIntegrationApplicationTest.class);

  @Autowired
  @Qualifier("producingChannel")
  private MessageChannel producingChannel;

  @Autowired
  private CountDownLatchHandler countDownLatchHandler;

  @Test
  void testIntegration() throws Exception {
    LOGGER.info("sending 10 messages");
    for (int i = 0; i < 10; i++) {
      GenericMessage<String> message =
          new GenericMessage<>("Hello Spring Integration Kafka " + i + "!");
      producingChannel.send(message);
      LOGGER.info("sent message='{}'", message.getPayload());
    }

    assertThat(countDownLatchHandler.getLatch().await(10, TimeUnit.SECONDS)).isTrue();
  }
}
```

In order to run the above example, open a command prompt in the project root folder and execute the following command (on Windows, use `mvnw` instead of `./mvnw`):

```bash
./mvnw test
```

Maven will download the needed dependencies, compile the code and run the test case. The result should be a successful build during which the following logs are generated:

```text
  .   ____          _            __ _ _
 /\\ / ___'_ __ _ _(_)_ __  __ _ \ \ \ \
( ( )\___ | '_ | '_| | '_ \/ _` | \ \ \ \
 \\/  ___)| |_)| | | | | || (_| |  ) ) ) )
  '  |____| .__|_| |_|_| |_\__, | / / / /
 =========|_|==============|___/=/_/_/_/
 :: Spring Boot ::                (v4.2.1)

2026-12-14T20:35:12.139+01:00  INFO 11604 --- [           main] .i.SpringKafkaIntegrationApplicationTest : sending 10 messages
2026-12-14T20:35:12.172+01:00  INFO 11604 --- [           main] .i.SpringKafkaIntegrationApplicationTest : sent message='Hello Spring Integration Kafka 0!'
2026-12-14T20:35:12.173+01:00  INFO 11604 --- [           main] .i.SpringKafkaIntegrationApplicationTest : sent message='Hello Spring Integration Kafka 1!'
...
2026-12-14T20:35:12.176+01:00  INFO 11604 --- [           main] .i.SpringKafkaIntegrationApplicationTest : sent message='Hello Spring Integration Kafka 9!'
2026-12-14T20:35:12.308+01:00  INFO 11604 --- [ntainer#0-0-C-1] c.c.k.i.channel.CountDownLatchHandler    : received message='Hello Spring Integration Kafka 0!'
2026-12-14T20:35:12.308+01:00  INFO 11604 --- [ntainer#0-0-C-1] c.c.k.i.channel.CountDownLatchHandler    : received message='Hello Spring Integration Kafka 1!'
...
2026-12-14T20:35:12.311+01:00  INFO 11604 --- [ntainer#0-0-C-1] c.c.k.i.channel.CountDownLatchHandler    : received message='Hello Spring Integration Kafka 9!'
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.207 s -- in com.codenotfound.kafka.integration.SpringKafkaIntegrationApplicationTest
[INFO]
[INFO] BUILD SUCCESS
```

> [!NOTE]
> On Windows, a message about failing to close the embedded Kafka cluster can appear at the end, because Windows will not delete a temporary file that is still locked. It does not affect the test result.

This concludes the example on how to connect Apache Kafka to Spring Integration channels. Next, have a look at [how to run Kafka locally](../docs/run-kafka-locally.md) to try the examples against a real broker.

If you found this sample useful or have a question you would like to ask, [open an issue or start a discussion on GitHub](https://github.com/code-not-found/spring-kafka/issues).
