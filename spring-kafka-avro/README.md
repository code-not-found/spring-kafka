# Spring Kafka Apache Avro Serializer Deserializer Example

_This tutorial is also on [codenotfound.com](https://codenotfound.com/blog/spring-kafka-avro/)._

This guide walks you through the process of sending and receiving [Apache Avro](https://avro.apache.org/) objects with Spring Kafka, Spring Boot and Maven. Avro is a data serialization system. It uses a JSON [schema](https://avro.apache.org/docs/1.12.0/specification/) to describe the data and serializes it to a compact binary format. You write the Avro serializer and deserializer yourself, so you can see what happens under the hood.

## What You Will Build

You will build an application that sends a `User` object to a Kafka topic and receives it again. The `User` class is generated from an Avro schema during the build, and a custom serializer and deserializer convert it to and from Avro's binary format.

## What You Need

* About 11 minutes to read
* A favorite text editor or IDE
* A JDK, version 17 or later. The example uses Java 25.
* Nothing else: the Maven wrapper downloads Maven for you, and the test starts its own Kafka broker, so you don't need to install Maven, Kafka or Docker.

> [!TIP]
> If you want to learn more about Spring Kafka, head over to the [Spring Kafka tutorials page](../README.md).

> [!NOTE]
> In a production setup you would typically store the schemas in a schema registry and let Confluent's or Apicurio's Avro serializers fetch them. That is not covered here: this example shows the plain Avro mechanics with `byte[]`.

## General Project Setup

Tools used:

* Spring Kafka 4.2 (managed by Spring Boot)
* Spring Boot 4.2
* Apache Avro 1.12
* Java 25
* Maven 3.10 (provided by the Maven wrapper)

We base the below example on the [Spring Kafka Hello World example](../spring-kafka-hello-world/README.md), which also explains how to generate the project with Spring Initializr and how to use the Maven wrapper. Two things are added to the Maven POM file:

* the `avro` dependency. Spring Boot does not manage the Avro version, so we define it in an `avro.version` property.
* the `avro-maven-plugin`, which generates a Java class from the Avro schema (`.avsc`) files during the build.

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
  <artifactId>spring-kafka-avro</artifactId>
  <version>0.0.1-SNAPSHOT</version>

  <name>spring-kafka-avro</name>
  <description>Spring Kafka Apache Avro Serializer Deserializer Example</description>
  <url>https://github.com/code-not-found/spring-kafka/tree/master/spring-kafka-avro</url>

  <properties>
    <java.version>25</java.version>
    <avro.version>1.12.2</avro.version>
  </properties>

  <dependencies>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-kafka</artifactId>
    </dependency>
    <dependency>
      <groupId>org.apache.avro</groupId>
      <artifactId>avro</artifactId>
      <version>${avro.version}</version>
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
      <plugin>
        <groupId>org.apache.avro</groupId>
        <artifactId>avro-maven-plugin</artifactId>
        <version>${avro.version}</version>
        <executions>
          <execution>
            <phase>generate-sources</phase>
            <goals>
              <goal>schema</goal>
            </goals>
            <configuration>
              <sourceDirectory>${project.basedir}/src/main/resources/avro/</sourceDirectory>
              <outputDirectory>${project.build.directory}/generated/avro</outputDirectory>
              <stringType>String</stringType>
            </configuration>
          </execution>
        </executions>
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

The `stringType` setting makes the generated class use `java.lang.String` instead of Avro's `CharSequence`/`Utf8` for string fields.

## Avro Schema

Avro schemas are defined in JSON. The schema below describes a `User` with a mandatory `name` and an optional (nullable) `favorite_number` and `favorite_color`. We save it as `user.avsc` in the `src/main/resources/avro` folder.

```json
{"namespace": "example.avro",
  "type": "record",
  "name": "User",
  "fields": [
    {"name": "name", "type": "string"},
    {"name": "favorite_number",  "type": ["int", "null"]},
    {"name": "favorite_color", "type": ["string", "null"]}
  ]
}
```

When you run `./mvnw generate-sources` (this also happens as part of every build), the Avro Maven plugin generates the `example.avro.User` class in the `target/generated/avro` folder. The class has a builder, getters and setters, and implements `SpecificRecord`.

## Avro Serializer

Kafka stores `byte[]`, so we need a [Serializer](https://kafka.apache.org/44/configuration/producer-configs/#producerconfigs_value.serializer) that turns a `User` into bytes. The Avro `SpecificDatumWriter` writes the object, using the schema of the generated class, to a binary encoder.

```java
package com.codenotfound.kafka.serializer;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.util.HexFormat;

import org.apache.avro.io.BinaryEncoder;
import org.apache.avro.io.DatumWriter;
import org.apache.avro.io.EncoderFactory;
import org.apache.avro.specific.SpecificDatumWriter;
import org.apache.avro.specific.SpecificRecordBase;
import org.apache.kafka.common.errors.SerializationException;
import org.apache.kafka.common.serialization.Serializer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class AvroSerializer<T extends SpecificRecordBase> implements Serializer<T> {

  private static final Logger LOGGER = LoggerFactory.getLogger(AvroSerializer.class);

  @Override
  public byte[] serialize(String topic, T data) {
    if (data == null) {
      return null;
    }

    LOGGER.debug("data='{}'", data);
    TrustedAvroClasses.trust(data.getClass());

    try (ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream()) {
      BinaryEncoder binaryEncoder =
          EncoderFactory.get().binaryEncoder(byteArrayOutputStream, null);

      DatumWriter<T> datumWriter = new SpecificDatumWriter<>(data.getSchema());
      datumWriter.write(data, binaryEncoder);

      binaryEncoder.flush();
      byte[] result = byteArrayOutputStream.toByteArray();

      LOGGER.debug("serialized data='{}'", HexFormat.of().withUpperCase().formatHex(result));
      return result;
    } catch (IOException ex) {
      throw new SerializationException(
          "Can't serialize data='" + data + "' for topic='" + topic + "'", ex);
    }
  }
}
```

The class is generic: it works with any class generated from an Avro schema (`SpecificRecordBase`).

### Trusting the Generated Class

The serializer calls `TrustedAvroClasses.trust()` before it writes anything. This is not specific to Kafka or Spring: it is needed by any Java code that uses generated Avro classes with **Avro 1.12.2 or newer**.

To read or write a generated class, Avro looks up the class by the name in the schema (here `example.avro.User`). An attacker who controls a schema could use this lookup to make Avro instantiate an arbitrary class. To prevent that, [Avro 1.12.2](https://github.com/apache/avro/releases/tag/release-1.12.2) only loads classes that are trusted. Out of the box, only a small set of JDK classes like `String` and `Integer` is trusted, so our own `User` class is refused:

```text
java.lang.SecurityException: Forbidden example.avro.User! This class is not trusted to be included in Avro schemas.
```

There are two ways to trust a class, as described in the Avro release notes:

* Set the `org.apache.avro.SERIALIZABLE_PACKAGES` (or `org.apache.avro.SERIALIZABLE_CLASSES`) system property, for example `-Dorg.apache.avro.SERIALIZABLE_PACKAGES=example.avro` on the `java` command line. The property must be set before Avro is first used, and it has to be set for every way you start the application, the tests included.
* Register the class through the `ClassSecurityValidator` API in code.

This example uses the second option, so it works without any extra setup. The small `TrustedAvroClasses` helper below adds a class to Avro's trusted classes. The serializer and the deserializer call it with the class they handle, so only the classes that are actually sent or received are trusted.

```java
package com.codenotfound.kafka.serializer;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

import org.apache.avro.util.ClassSecurityValidator;

/**
 * Since Avro 1.12.2 only a small set of classes is trusted when Avro resolves a class from a schema
 * name. This helper adds the generated Avro classes that are (de)serialized to the trusted classes.
 */
final class TrustedAvroClasses {

  private static final Set<Class<?>> TRUSTED = ConcurrentHashMap.newKeySet();

  private TrustedAvroClasses() {
  }

  static void trust(Class<?> avroClass) {
    if (avroClass != null && TRUSTED.add(avroClass)) {
      ClassSecurityValidator.setGlobal(ClassSecurityValidator.composite(
          ClassSecurityValidator.getGlobal(), ClassSecurityValidator.builder().add(avroClass).build()));
    }
  }
}
```

## Avro Deserializer

The `AvroDeserializer` does the reverse. It uses a `SpecificDatumReader` to turn the bytes into an instance of the target class, which must be known up front because the bytes do not contain the schema.

Kafka creates the deserializer from the class name in the configuration, so it needs a no-argument constructor. In that case the target class is read from the `avro.value.type` consumer property in the `configure()` method. For use in code and tests there is also a constructor that takes the class directly.

```java
package com.codenotfound.kafka.serializer;

import java.util.Arrays;
import java.util.HexFormat;
import java.util.Map;

import org.apache.avro.io.Decoder;
import org.apache.avro.io.DecoderFactory;
import org.apache.avro.specific.SpecificDatumReader;
import org.apache.avro.specific.SpecificRecordBase;
import org.apache.kafka.common.errors.SerializationException;
import org.apache.kafka.common.serialization.Deserializer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class AvroDeserializer<T extends SpecificRecordBase> implements Deserializer<T> {

  // consumer property with the class name of the Avro object to deserialize to
  public static final String TARGET_TYPE_CONFIG = "avro.value.type";

  private static final Logger LOGGER = LoggerFactory.getLogger(AvroDeserializer.class);

  private Class<T> targetType;

  // used by Kafka, the target type is read from the TARGET_TYPE_CONFIG property
  public AvroDeserializer() {
  }

  public AvroDeserializer(Class<T> targetType) {
    this.targetType = targetType;
  }

  @SuppressWarnings("unchecked")
  @Override
  public void configure(Map<String, ?> configs, boolean isKey) {
    Object type = configs.get(TARGET_TYPE_CONFIG);
    if (type != null) {
      try {
        targetType = (Class<T>) Class.forName(type.toString());
      } catch (ClassNotFoundException ex) {
        throw new IllegalArgumentException(
            "Can't find the Avro class '" + type + "' set in " + TARGET_TYPE_CONFIG, ex);
      }
    }
  }

  @Override
  public T deserialize(String topic, byte[] data) {
    if (data == null) {
      return null;
    }

    TrustedAvroClasses.trust(targetType);
    LOGGER.debug("data='{}'", HexFormat.of().withUpperCase().formatHex(data));

    try {
      // the schema to decode with is retrieved from the target type
      SpecificDatumReader<T> datumReader = new SpecificDatumReader<>(targetType);
      Decoder decoder = DecoderFactory.get().binaryDecoder(data, null);

      T result = datumReader.read(null, decoder);

      LOGGER.debug("deserialized data='{}'", result);
      return result;
    } catch (Exception ex) {
      throw new SerializationException("Can't deserialize data '" + Arrays.toString(data)
          + "' from topic '" + topic + "'", ex);
    }
  }
}
```

## Producing and Consuming Avro Messages

We configure everything in the `application.yml` file under `src/main/resources`. Spring Boot creates the `KafkaTemplate` and the listener container factory from it, so the only things we need to set are the Avro serializer and deserializer classes and the target type of the deserializer.

```yaml
spring:
  kafka:
    # list of host:port pairs used for establishing the initial connections to the Kafka cluster
    bootstrap-servers: localhost:9092
    producer:
      key-serializer: org.apache.kafka.common.serialization.StringSerializer
      value-serializer: com.codenotfound.kafka.serializer.AvroSerializer
    consumer:
      # allows a pool of processes to divide the work of consuming and processing records
      group-id: avro
      # automatically reset the offset to the earliest offset
      auto-offset-reset: earliest
      key-deserializer: org.apache.kafka.common.serialization.StringDeserializer
      value-deserializer: com.codenotfound.kafka.serializer.AvroDeserializer
      properties:
        # the Avro class the messages are deserialized to
        avro.value.type: example.avro.User

app:
  topic:
    avro: avro.t

logging:
  level:
    root: WARN
    com.codenotfound: INFO
```

The `Sender` and `Receiver` are identical to the ones of the [JSON example](../spring-kafka-json/README.md), only the type is now the generated `User` class.

```java
package com.codenotfound.kafka.producer;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

import example.avro.User;

@Component
public class Sender {

  private static final Logger LOGGER = LoggerFactory.getLogger(Sender.class);

  private final KafkaTemplate<String, User> kafkaTemplate;

  private final String avroTopic;

  public Sender(KafkaTemplate<String, User> kafkaTemplate,
      @Value("${app.topic.avro}") String avroTopic) {
    this.kafkaTemplate = kafkaTemplate;
    this.avroTopic = avroTopic;
  }

  public void send(User user) {
    LOGGER.info("sending user='{}'", user);
    kafkaTemplate.send(avroTopic, user);
  }
}
```

```java
package com.codenotfound.kafka.consumer;

import java.util.concurrent.CountDownLatch;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

import example.avro.User;

@Component
public class Receiver {

  private static final Logger LOGGER = LoggerFactory.getLogger(Receiver.class);

  private final CountDownLatch latch = new CountDownLatch(1);

  private volatile User receivedUser;

  public CountDownLatch getLatch() {
    return latch;
  }

  public User getReceivedUser() {
    return receivedUser;
  }

  @KafkaListener(topics = "${app.topic.avro}")
  public void receive(User user) {
    LOGGER.info("received user='{}'", user);
    receivedUser = user;
    latch.countDown();
  }
}
```

## Testing the Serializer and Deserializer

To check that our serializer and deserializer do what we expect, two unit tests compare against the known binary encoding of a `User` with name `John Doe`, favorite color `green` and no favorite number. Avro encodes the name as a length followed by the UTF-8 bytes (`10 4A6F686E20446F65`), the empty union as the index of `null` (`02`) and finally the `green` color as a union index (`00`) plus length and bytes (`0A 677265656E`).

The other test cases cover the edge cases: a `null` value (Kafka uses it for tombstone records) is passed through as `null`, an unknown target type fails when the deserializer is configured, and bytes that are not valid Avro result in a `SerializationException`.

```java
package com.codenotfound.kafka.serializer;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.HexFormat;

import org.junit.jupiter.api.Test;

import example.avro.User;

class AvroSerializerTest {

  @Test
  void testSerialize() {
    User user = User.newBuilder().setName("John Doe").setFavoriteColor("green")
        .setFavoriteNumber(null).build();

    try (AvroSerializer<User> avroSerializer = new AvroSerializer<>()) {
      assertThat(avroSerializer.serialize("avro.t", user))
          .isEqualTo(HexFormat.of().parseHex("104A6F686E20446F6502000A677265656E"));
    }
  }

  @Test
  void testSerializeNull() {
    try (AvroSerializer<User> avroSerializer = new AvroSerializer<>()) {
      assertThat(avroSerializer.serialize("avro.t", null)).isNull();
    }
  }
}
```

```java
package com.codenotfound.kafka.serializer;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.HexFormat;
import java.util.Map;

import org.apache.kafka.common.errors.SerializationException;
import org.junit.jupiter.api.Test;

import example.avro.User;

class AvroDeserializerTest {

  private static final byte[] JOHN_DOE =
      HexFormat.of().parseHex("104A6F686E20446F6502000A677265656E");

  private final User user = User.newBuilder().setName("John Doe").setFavoriteColor("green")
      .setFavoriteNumber(null).build();

  @Test
  void testDeserialize() {
    try (AvroDeserializer<User> avroDeserializer = new AvroDeserializer<>(User.class)) {
      assertThat(avroDeserializer.deserialize("avro.t", JOHN_DOE)).isEqualTo(user);
    }
  }

  @Test
  void testDeserializeWithConfiguredType() {
    try (AvroDeserializer<User> avroDeserializer = new AvroDeserializer<>()) {
      avroDeserializer.configure(
          Map.of(AvroDeserializer.TARGET_TYPE_CONFIG, User.class.getName()), false);

      assertThat(avroDeserializer.deserialize("avro.t", JOHN_DOE)).isEqualTo(user);
    }
  }

  @Test
  void testConfigureWithUnknownType() {
    try (AvroDeserializer<User> avroDeserializer = new AvroDeserializer<>()) {
      Map<String, String> configs =
          Map.of(AvroDeserializer.TARGET_TYPE_CONFIG, "example.avro.Unknown");

      assertThatThrownBy(() -> avroDeserializer.configure(configs, false))
          .isInstanceOf(IllegalArgumentException.class);
    }
  }

  @Test
  void testDeserializeNull() {
    try (AvroDeserializer<User> avroDeserializer = new AvroDeserializer<>(User.class)) {
      assertThat(avroDeserializer.deserialize("avro.t", null)).isNull();
    }
  }

  @Test
  void testDeserializeInvalidData() {
    try (AvroDeserializer<User> avroDeserializer = new AvroDeserializer<>(User.class)) {
      byte[] invalidData = {(byte) 0xFF};

      assertThatThrownBy(() -> avroDeserializer.deserialize("avro.t", invalidData))
          .isInstanceOf(SerializationException.class);
    }
  }
}
```

## Test Sending and Receiving Avro Messages on Kafka

The `SpringKafkaApplicationTest` test case sends a `User` to the `avro.t` topic of an [embedded Kafka broker](../spring-kafka-unit-test-classrule/README.md) and verifies that the `Receiver` gets back an equal object.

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

import example.avro.User;

@SpringBootTest
@EmbeddedKafka(partitions = 1, topics = "avro.t",
    bootstrapServersProperty = "spring.kafka.bootstrap-servers")
class SpringKafkaApplicationTest {

  @Autowired
  private Sender sender;

  @Autowired
  private Receiver receiver;

  @Test
  void testReceiver() throws Exception {
    User user = User.newBuilder().setName("John Doe").setFavoriteColor("green")
        .setFavoriteNumber(null).build();
    sender.send(user);

    assertThat(receiver.getLatch().await(10, TimeUnit.SECONDS)).isTrue();
    assertThat(receiver.getReceivedUser()).isEqualTo(user);
  }
}
```

In order to run the above example, open a command prompt in the project root folder and execute the following command (on Windows, use `mvnw` instead of `./mvnw`):

```bash
./mvnw test
```

Maven will download the needed dependencies, generate the `User` class, compile the code and run the test cases. The result should be a successful build during which the following logs are generated:

```text
  .   ____          _            __ _ _
 /\\ / ___'_ __ _ _(_)_ __  __ _ \ \ \ \
( ( )\___ | '_ | '_| | '_ \/ _` | \ \ \ \
 \\/  ___)| |_)| | | | | || (_| |  ) ) ) )
  '  |____| .__|_| |_|_| |_\__, | / / / /
 =========|_|==============|___/=/_/_/_/
 :: Spring Boot ::                (v4.2.1)

2026-12-14T20:33:24.324+01:00  INFO 20492 --- [           main] com.codenotfound.kafka.producer.Sender   : sending user='{"name": "John Doe", "favorite_number": null, "favorite_color": "green"}'
2026-12-14T20:33:24.495+01:00  INFO 20492 --- [ntainer#0-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received user='{"name": "John Doe", "favorite_number": null, "favorite_color": "green"}'
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.763 s -- in com.codenotfound.kafka.SpringKafkaApplicationTest
[INFO] Tests run: 8, Failures: 0, Errors: 0, Skipped: 0
[INFO]
[INFO] BUILD SUCCESS
```

> [!NOTE]
> On Windows, a message about failing to close the embedded Kafka cluster can appear at the end, because Windows will not delete a temporary file that is still locked. It does not affect the test result.

This concludes the example on how to write an Avro serializer and deserializer for Apache Kafka with Spring Kafka. A next step is to [use Spring Integration with Spring Kafka](../spring-kafka-spring-integration-helloworld/README.md).

If you found this sample useful or have a question you would like to ask, [open an issue or start a discussion on GitHub](https://github.com/code-not-found/spring-kafka/issues).
