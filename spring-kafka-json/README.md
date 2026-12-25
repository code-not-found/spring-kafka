# Spring Kafka JSON Serializer Deserializer Example

_This tutorial is also on [codenotfound.com](https://codenotfound.com/blog/spring-kafka-json/)._

This guide walks you through the process of sending and receiving Java objects as [JSON](https://www.json.org/) with Spring Kafka, Spring Boot and Maven. JSON (JavaScript Object Notation) is a lightweight, human-readable data-interchange format, which makes it a popular choice for Kafka messages.

## What You Will Build

You will build an application that sends a `Car` object to a Kafka topic and receives it again. Spring Kafka's JSON serializer turns the object into JSON on the way out, and the JSON deserializer turns it back into a `Car` on the way in.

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

[Apache Kafka](https://kafka.apache.org/) stores and transports `byte` arrays in its topics. It ships with a number of [built-in (de)serializers](https://kafka.apache.org/44/streams/developer-guide/datatypes/#primitive-and-basic-types) for types such as `String`, `Long` and `byte[]`, but a JSON one is not included. Luckily, Spring Kafka includes a support package with a [JSON serializer and deserializer](https://docs.spring.io/spring-kafka/reference/kafka/serdes.html) that use [Jackson](https://github.com/FasterXML/jackson) under the hood: `JacksonJsonSerializer` and `JacksonJsonDeserializer`.

> [!NOTE]
> Spring Kafka 4 is built on Jackson 3. The `JsonSerializer` and `JsonDeserializer` that older versions of this tutorial used (Jackson 2) are deprecated and will be removed in a future version. Use the `JacksonJson*` classes for new code.

We base the below example on the [Spring Kafka Hello World example](../spring-kafka-hello-world/README.md), which also explains how to generate the project with Spring Initializr and how to use the Maven wrapper. The only thing that needs to be added to the Maven POM file for working with JSON is the `spring-boot-starter-jackson` dependency, which brings in the Jackson 3 libraries.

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
  <artifactId>spring-kafka-json</artifactId>
  <version>0.0.1-SNAPSHOT</version>

  <name>spring-kafka-json</name>
  <description>Spring Kafka JSON Serializer Deserializer Example</description>
  <url>https://github.com/code-not-found/spring-kafka/tree/master/spring-kafka-json</url>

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
      <artifactId>spring-boot-starter-jackson</artifactId>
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

## Object Model to Serialize/Deserialize

To illustrate the example we will send a `Car` object to a `json.t` topic. A Java [record](https://docs.oracle.com/en/java/javase/25/language/records.html) is a good fit for a message type: it is immutable, has no boilerplate and comes with `equals()` and `toString()`. Jackson 3 supports records out of the box.

```java
package com.codenotfound.model;

public record Car(String make, String manufacturer, String id) {
}
```

## Producing JSON Messages to a Kafka Topic

To use the `JacksonJsonSerializer`, we set the producer's `value-serializer` property to that class. We keep the `StringSerializer` for the key. Spring Boot creates the `ProducerFactory` and `KafkaTemplate` from these properties, so there is no configuration class to write. All of this goes in the `application.yml` file under `src/main/resources`, which we will complete in the next section.

<!-- readme-check: skip -->
```yaml
spring:
  kafka:
    producer:
      key-serializer: org.apache.kafka.common.serialization.StringSerializer
      value-serializer: org.springframework.kafka.support.serializer.JacksonJsonSerializer
```

The only change to the `Sender` compared to the Hello World example is that its `send()` method accepts a `Car` and that the `KafkaTemplate` generic type changes from `String` to `Car`. This will result in the `Car` object being serialized to JSON. The name of the topic comes from the `app.topic.json` property.

```java
package com.codenotfound.kafka.producer;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

import com.codenotfound.model.Car;

@Component
public class Sender {

  private static final Logger LOGGER = LoggerFactory.getLogger(Sender.class);

  private final KafkaTemplate<String, Car> kafkaTemplate;

  private final String jsonTopic;

  public Sender(KafkaTemplate<String, Car> kafkaTemplate,
      @Value("${app.topic.json}") String jsonTopic) {
    this.kafkaTemplate = kafkaTemplate;
    this.jsonTopic = jsonTopic;
  }

  public void send(Car car) {
    LOGGER.info("sending car='{}'", car);
    kafkaTemplate.send(jsonTopic, car);
  }
}
```

## Consuming JSON Messages from a Kafka Topic

To receive the JSON message we set the consumer's `value-deserializer` property to the `JacksonJsonDeserializer` class. A deserializer needs to know the class it has to turn the `byte[]` into. We tell it with the `spring.json.value.default.type` consumer property, which points to our `Car` record.

Below is the complete `application.yml`:

```yaml
spring:
  kafka:
    # list of host:port pairs used for establishing the initial connections to the Kafka cluster
    bootstrap-servers: localhost:9092
    producer:
      key-serializer: org.apache.kafka.common.serialization.StringSerializer
      value-serializer: org.springframework.kafka.support.serializer.JacksonJsonSerializer
    consumer:
      # allows a pool of processes to divide the work of consuming and processing records
      group-id: json
      # automatically reset the offset to the earliest offset
      auto-offset-reset: earliest
      key-deserializer: org.apache.kafka.common.serialization.StringDeserializer
      value-deserializer: org.springframework.kafka.support.serializer.JacksonJsonDeserializer
      properties:
        # the class the JSON messages are deserialized to
        spring.json.value.default.type: com.codenotfound.model.Car

app:
  topic:
    json: json.t

logging:
  level:
    root: WARN
    com.codenotfound: INFO
```

> [!NOTE]
> By default, the `JacksonJsonDeserializer` only deserializes classes from a few trusted packages (`java.util` and `java.lang`). It is a security measure, as deserializing arbitrary classes can be dangerous. The class set with `spring.json.value.default.type` is trusted automatically. If the class is not trusted you get an `IllegalArgumentException: The class '...' is not in the trusted packages`. In that case, add its package to the `spring.json.trusted.packages` property.

Identical to the `Sender`, the argument of the `receive()` method of the `Receiver` class needs to be the `Car` type. In addition to the `CountDownLatch`, the `Receiver` stores the car it received, so that our test can verify that the JSON round trip delivered the same car.

```java
package com.codenotfound.kafka.consumer;

import java.util.concurrent.CountDownLatch;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

import com.codenotfound.model.Car;

@Component
public class Receiver {

  private static final Logger LOGGER = LoggerFactory.getLogger(Receiver.class);

  private final CountDownLatch latch = new CountDownLatch(1);

  private volatile Car receivedCar;

  public CountDownLatch getLatch() {
    return latch;
  }

  public Car getReceivedCar() {
    return receivedCar;
  }

  @KafkaListener(topics = "${app.topic.json}")
  public void receive(Car car) {
    LOGGER.info("received car='{}'", car);
    receivedCar = car;
    latch.countDown();
  }
}
```

## Test Sending and Receiving JSON Messages on Kafka

The Maven project contains a `SpringKafkaApplicationTest` test case to demonstrate the above sample code. The `@EmbeddedKafka` annotation [starts an embedded Kafka broker](../spring-kafka-unit-test-classrule/README.md) and, with its `bootstrapServersProperty` attribute, makes the application connect to it.

In the `testReceive()` test case we create a `Car` object and send it to the `json.t` topic. The `CountDownLatch` of the `Receiver` is then used to verify that a message was received, and we assert that the received car is equal to the one we sent. As the `Car` is a record, `equals()` compares all the fields.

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
import com.codenotfound.model.Car;

@SpringBootTest
@EmbeddedKafka(partitions = 1, topics = "json.t",
    bootstrapServersProperty = "spring.kafka.bootstrap-servers")
class SpringKafkaApplicationTest {

  @Autowired
  private Sender sender;

  @Autowired
  private Receiver receiver;

  @Test
  void testReceive() throws Exception {
    Car car = new Car("Passat", "Volkswagen", "ABC-123");
    sender.send(car);

    assertThat(receiver.getLatch().await(10, TimeUnit.SECONDS)).isTrue();
    assertThat(receiver.getReceivedCar()).isEqualTo(car);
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

2026-12-14T20:25:47.214+01:00  INFO 4404 --- [           main] com.codenotfound.kafka.producer.Sender   : sending car='Car[make=Passat, manufacturer=Volkswagen, id=ABC-123]'
2026-12-14T20:25:47.387+01:00  INFO 4404 --- [ntainer#0-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received car='Car[make=Passat, manufacturer=Volkswagen, id=ABC-123]'
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.970 s -- in com.codenotfound.kafka.SpringKafkaApplicationTest
[INFO]
[INFO] Results:
[INFO]
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0
[INFO]
[INFO] BUILD SUCCESS
```

> [!NOTE]
> On Windows, a message about failing to close the embedded Kafka cluster can appear at the end, because Windows will not delete a temporary file that is still locked. It does not affect the test result.

This concludes the example on how to use the Spring Kafka `JacksonJsonSerializer` and `JacksonJsonDeserializer` in combination with Apache Kafka. A next step is to [consume different message types from multiple topics](../spring-kafka-multiple-topics/README.md).

If you found this sample useful or have a question you would like to ask, [open an issue or start a discussion on GitHub](https://github.com/code-not-found/spring-kafka/issues).
