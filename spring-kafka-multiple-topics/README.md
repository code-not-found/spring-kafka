# Spring Kafka Consume Multiple Topics Example

_This tutorial is also on [codenotfound.com](https://codenotfound.com/blog/spring-kafka-multiple-topics/)._

This guide walks you through the process of **consuming different message types from multiple Kafka topics** with Spring Kafka and Spring Boot. Real applications rarely consume a single type of message. An order service, for example, may listen to one topic with payments and another one with shipments.

## What You Will Build

You will build an application that sends a `Foo` object to one topic and a `Bar` object to another. A receiver has one listener method per topic, and Spring Kafka converts each JSON message to the Java type that the method expects.

## What You Need

* About 7 minutes to read
* A favorite text editor or IDE
* A JDK, version 17 or later. The example uses Java 25.
* Nothing else: the Maven wrapper downloads Maven for you, and the test starts its own Kafka broker, so you don't need to install Maven, Kafka or Docker.

> [!TIP]
> If you want to learn more about Spring Kafka, head over to the [Spring Kafka tutorials page](../README.md).

## General Project Setup

Tools used:

* Spring Kafka 4.2 (managed by Spring Boot)
* Spring Boot 4.2
* Java 25
* Maven 3.10 (provided by the Maven wrapper)

This example builds on the [Spring Kafka JSON Serializer Deserializer Example](../spring-kafka-json/README.md). The `pom.xml` is identical, apart from the name of the project: it contains the `spring-boot-starter-kafka` dependency, the `spring-boot-starter-jackson` dependency for JSON support and, in test scope, the `spring-boot-starter-kafka-test` dependency. The Hello World example explains [how to generate the project](../spring-kafka-hello-world/README.md) and how to use the Maven wrapper.

The project has the following directory structure:

```text
spring-kafka-multiple-topics
├── .mvn/wrapper/maven-wrapper.properties
├── mvnw
├── mvnw.cmd
├── pom.xml
└── src
    ├── main
    │   ├── java/com/codenotfound
    │   │   ├── kafka
    │   │   │   ├── JsonMessageConverterConfig.java
    │   │   │   ├── SpringKafkaApplication.java
    │   │   │   ├── consumer
    │   │   │   │   └── Receiver.java
    │   │   │   └── producer
    │   │   │       └── Sender.java
    │   │   └── model
    │   │       ├── Bar.java
    │   │       └── Foo.java
    │   └── resources
    │       └── application.yml
    └── test
        └── java/com/codenotfound/kafka
            └── SpringKafkaApplicationTest.java
```

## Object Model

To illustrate the example we will send two different types of messages: a `Foo` to the `foo.t` topic and a `Bar` to the `bar.t` topic. Both are simple Java records.

```java
package com.codenotfound.model;

public record Foo(String foo) {
}
```

```java
package com.codenotfound.model;

public record Bar(String bar) {
}
```

## Converting Messages to and from JSON

In the JSON example we configured a `JacksonJsonDeserializer` for one specific class, which is fine for a topic with a single type of message. For a consumer that handles several types, a **message converter** is a simpler fit, because the target type can come from the listener method itself.

Instead of letting the Kafka client (de)serialize the value, we keep sending and receiving plain `String` values (the default in Spring Boot) and let a `StringJacksonJsonMessageConverter` convert between those JSON strings and Java objects:

* When sending, the converter turns the payload object into a JSON string.
* When receiving, it turns the JSON string into the type of the parameter of the listener method. This is what allows a different type per `@KafkaListener` method.

All we have to do is define the converter as a bean. Spring Boot adds a `RecordMessageConverter` bean to both the auto-configured `KafkaTemplate` and the auto-configured listener container factory.

```java
package com.codenotfound.kafka;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.support.converter.RecordMessageConverter;
import org.springframework.kafka.support.converter.StringJacksonJsonMessageConverter;

@Configuration
public class JsonMessageConverterConfig {

  // Spring Boot adds this converter to the auto-configured KafkaTemplate
  // and to the auto-configured listener container factory
  @Bean
  public RecordMessageConverter jsonMessageConverter() {
    return new StringJacksonJsonMessageConverter();
  }
}
```

> [!NOTE]
> Older versions of this tutorial used the `StringJsonMessageConverter`, which is based on Jackson 2. It is deprecated in Spring Kafka 4 and replaced by the `StringJacksonJsonMessageConverter`, which is based on Jackson 3.

## Producing Messages to Multiple Topics

As the `Sender` has to be able to send different objects to different topics, its `send()` method takes the name of the topic and any `Object` as payload. We build a Spring `Message` that contains the payload and the target topic in the `KafkaHeaders.TOPIC` header. The `KafkaTemplate` sends it to that topic after converting the payload to JSON.

```java
package com.codenotfound.kafka.producer;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.support.KafkaHeaders;
import org.springframework.messaging.support.MessageBuilder;
import org.springframework.stereotype.Component;

@Component
public class Sender {

  private static final Logger LOGGER = LoggerFactory.getLogger(Sender.class);

  private final KafkaTemplate<String, ?> kafkaTemplate;

  public Sender(KafkaTemplate<String, ?> kafkaTemplate) {
    this.kafkaTemplate = kafkaTemplate;
  }

  public void send(String topic, Object payload) {
    LOGGER.info("sending payload='{}' to topic='{}'", payload, topic);
    kafkaTemplate.send(MessageBuilder.withPayload(payload)
        .setHeader(KafkaHeaders.TOPIC, topic).build());
  }
}
```

## Consuming Messages from Multiple Topics

The `Receiver` has two methods that are each annotated with `@KafkaListener`. One listens to the `bar.t` topic and takes a `Bar`, the other listens to the `foo.t` topic and takes a `Foo`. Spring Kafka creates a separate message listener container for each of them.

The names of the topics come from properties in the `application.yml` file. As the `Receiver` has to wait for two messages, the `CountDownLatch` starts at 2 and every listener method lowers it. The received objects are stored so that our test can verify them.

```java
package com.codenotfound.kafka.consumer;

import java.util.concurrent.CountDownLatch;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

import com.codenotfound.model.Bar;
import com.codenotfound.model.Foo;

@Component
public class Receiver {

  private static final Logger LOGGER = LoggerFactory.getLogger(Receiver.class);

  private final CountDownLatch latch = new CountDownLatch(2);

  private volatile Bar receivedBar;

  private volatile Foo receivedFoo;

  public CountDownLatch getLatch() {
    return latch;
  }

  public Bar getReceivedBar() {
    return receivedBar;
  }

  public Foo getReceivedFoo() {
    return receivedFoo;
  }

  @KafkaListener(topics = "${app.topic.bar}")
  public void receiveBar(Bar bar) {
    LOGGER.info("received {}", bar);
    receivedBar = bar;
    latch.countDown();
  }

  @KafkaListener(topics = "${app.topic.foo}")
  public void receiveFoo(Foo foo) {
    LOGGER.info("received {}", foo);
    receivedFoo = foo;
    latch.countDown();
  }
}
```

The `application.yml` file under `src/main/resources` contains the Kafka properties and the names of the two topics:

```yaml
spring:
  kafka:
    # list of host:port pairs used for establishing the initial connections to the Kafka cluster
    bootstrap-servers: localhost:9092
    consumer:
      # allows a pool of processes to divide the work of consuming and processing records
      group-id: multiple-topics
      # automatically reset the offset to the earliest offset
      auto-offset-reset: earliest

app:
  topic:
    bar: bar.t
    foo: foo.t

logging:
  level:
    root: WARN
    com.codenotfound: INFO
```

> [!NOTE]
> If all the topics carry the same type of message, you don't need a listener method per topic. The `topics` attribute of `@KafkaListener` accepts several topics (`@KafkaListener(topics = {"foo.t", "bar.t"})`), and there is a `topicPattern` attribute to subscribe to all topics that match a regular expression.

## Testing the Consumer

The `SpringKafkaApplicationTest` test case starts an [embedded Kafka broker](../spring-kafka-unit-test-classrule/README.md) with both topics. In the `testReceive()` test case we send a `Bar` and a `Foo` to their topics. We then wait for the `CountDownLatch` of the `Receiver` to reach zero, which means both messages were processed, and assert that the received objects are equal to the ones we sent.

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
import com.codenotfound.model.Bar;
import com.codenotfound.model.Foo;

@SpringBootTest
@EmbeddedKafka(partitions = 1, topics = {"bar.t", "foo.t"},
    bootstrapServersProperty = "spring.kafka.bootstrap-servers")
class SpringKafkaApplicationTest {

  private static final String BAR_TOPIC = "bar.t";
  private static final String FOO_TOPIC = "foo.t";

  @Autowired
  private Sender sender;

  @Autowired
  private Receiver receiver;

  @Test
  void testReceive() throws Exception {
    Bar bar = new Bar("bar");
    Foo foo = new Foo("foo");

    sender.send(BAR_TOPIC, bar);
    sender.send(FOO_TOPIC, foo);

    assertThat(receiver.getLatch().await(10, TimeUnit.SECONDS)).isTrue();
    assertThat(receiver.getReceivedBar()).isEqualTo(bar);
    assertThat(receiver.getReceivedFoo()).isEqualTo(foo);
  }
}
```

In order to run the test, open a command prompt in the project root folder and execute the following command (on Windows, use `mvnw` instead of `./mvnw`):

```bash
./mvnw test
```

The result is a successful build during which the two messages are sent and received by their own listener:

```text
  .   ____          _            __ _ _
 /\\ / ___'_ __ _ _(_)_ __  __ _ \ \ \ \
( ( )\___ | '_ | '_| | '_ \/ _` | \ \ \ \
 \\/  ___)| |_)| | | | | || (_| |  ) ) ) )
  '  |____| .__|_| |_|_| |_\__, | / / / /
 =========|_|==============|___/=/_/_/_/
 :: Spring Boot ::                (v4.2.1)

2026-12-14T20:27:44.821+01:00  INFO 8928 --- [           main] com.codenotfound.kafka.producer.Sender   : sending payload='Bar[bar=bar]' to topic='bar.t'
2026-12-14T20:27:44.882+01:00  INFO 8928 --- [           main] com.codenotfound.kafka.producer.Sender   : sending payload='Foo[foo=foo]' to topic='foo.t'
2026-12-14T20:27:45.035+01:00  INFO 8928 --- [ntainer#0-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received Bar[bar=bar]
2026-12-14T20:27:45.035+01:00  INFO 8928 --- [ntainer#1-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received Foo[foo=foo]
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.185 s -- in com.codenotfound.kafka.SpringKafkaApplicationTest
[INFO]
[INFO] Results:
[INFO]
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0
[INFO]
[INFO] BUILD SUCCESS
```

> [!NOTE]
> On Windows, a message about failing to close the embedded Kafka cluster can appear at the end, because Windows will not delete a temporary file that is still locked. It does not affect the test result.

This concludes the example on how to consume different message types from multiple Kafka topics with Spring Kafka. Next, learn how to [receive messages in batches](../spring-kafka-batch-listener/README.md).

If you found this sample useful or have a question you would like to ask, [open an issue or start a discussion on GitHub](https://github.com/code-not-found/spring-kafka/issues).
