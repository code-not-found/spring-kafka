# Spring Kafka Batch Listener Example

_This tutorial is also on [codenotfound.com](https://codenotfound.com/blog/spring-kafka-batch-listener/)._

This guide walks you through the process of setting up a Spring Kafka **batch listener** with Spring Boot and Maven. A batch listener receives all the records of a single consumer poll at once, instead of one record at a time. This is useful when you can process messages more efficiently in bulk, for example by writing them to a database in a single call.

## What You Will Build

You will build an application that sends 20 messages to a Kafka topic and a `@KafkaListener` that receives them in batches of at most 10 messages. A test checks that all messages arrive and that no batch is larger than the configured size.

## What You Need

* About 6 minutes to read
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

The general project setup and the `Sender` are identical to the [Spring Kafka Hello World example](../spring-kafka-hello-world/README.md), so we won't go into detail on how they are set up. The only difference is that the `send()` method of the `Sender` takes the topic as a parameter:

```java
public void send(String topic, String data) {
  LOGGER.info("sending data='{}' to topic='{}'", data, topic);
  kafkaTemplate.send(topic, data);
}
```

The project has the following directory structure:

```text
spring-kafka-batch-listener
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

## Configuring a Batch Listener and Batch Size

Enabling the batch receiving of messages is done with one property in the `application.yml`: `spring.kafka.listener.type` is set to `batch`. Spring Boot then configures the listener container factory for batch listening.

By default, the number of records in each batch is dynamically calculated. By setting the Kafka consumer property `max.poll.records` (the `spring.kafka.consumer.max-poll-records` property in Spring Boot, which defaults to 500) we can set an upper limit for the batch size. For this example, we define a maximum of 10 messages to be returned per poll.

```yaml
spring:
  kafka:
    # list of host:port pairs used for establishing the initial connections to the Kafka cluster
    bootstrap-servers: localhost:9092
    consumer:
      # allows a pool of processes to divide the work of consuming and processing records
      group-id: batch
      # automatically reset the offset to the earliest offset
      auto-offset-reset: earliest
      # maximum number of records returned per poll, this is the upper limit of the batch size
      max-poll-records: 10
    listener:
      # enable batch listening
      type: batch

app:
  topic:
    batch: batch.t

logging:
  level:
    root: WARN
    com.codenotfound: INFO
```

The `receive()` method of the `Receiver` listener POJO needs to accept a `List` of payloads (in this example simple `String` objects). Alternatively, a list of `Message<?>` or `ConsumerRecord<?, ?>` objects can be used.

For logging purposes, we also add the partition and offset headers of each message to the `receive()` method. These headers are available in a list and map to the received messages based on the index within the list.

> [!NOTE]
> The constant for the partition header was renamed. Older versions of this tutorial used `KafkaHeaders.RECEIVED_PARTITION_ID`, it is now `KafkaHeaders.RECEIVED_PARTITION`.

The `CountDownLatch` is created with a count of 20, so that we can send out a batch of 20 messages in the test. The `Receiver` also keeps track of the size of every batch it receives, so that the test can verify the upper limit.

```java
package com.codenotfound.kafka.consumer;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.CountDownLatch;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.support.KafkaHeaders;
import org.springframework.messaging.handler.annotation.Header;
import org.springframework.stereotype.Component;

@Component
public class Receiver {

  private static final Logger LOGGER = LoggerFactory.getLogger(Receiver.class);

  public static final int COUNT = 20;

  private final CountDownLatch latch = new CountDownLatch(COUNT);

  private final List<Integer> batchSizes = new CopyOnWriteArrayList<>();

  public CountDownLatch getLatch() {
    return latch;
  }

  public List<Integer> getBatchSizes() {
    return batchSizes;
  }

  @KafkaListener(id = "batch-listener", topics = "${app.topic.batch}")
  public void receive(List<String> data,
      @Header(KafkaHeaders.RECEIVED_PARTITION) List<Integer> partitions,
      @Header(KafkaHeaders.OFFSET) List<Long> offsets) {

    LOGGER.info("start of batch receive of {} messages", data.size());
    batchSizes.add(data.size());
    for (int i = 0; i < data.size(); i++) {
      LOGGER.info("received message='{}' with partition-offset='{}'",
          data.get(i), partitions.get(i) + "-" + offsets.get(i));
      // handle message
      latch.countDown();
    }
    LOGGER.info("end of batch receive");
  }
}
```

## Testing the Batch Listener

The `SpringKafkaApplicationTest` test case starts an [embedded Kafka broker](../spring-kafka-unit-test-classrule/README.md) with the `@EmbeddedKafka` annotation. The `batch.t` topic is created with 2 partitions.

The `testReceive()` method uses a `for` loop to send out as many messages as the `CountDownLatch` of the `Receiver` was configured with. It then waits for the latch and verifies that no batch was bigger than the 10 messages we configured and that the batches together contain all 20 messages.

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
@EmbeddedKafka(partitions = 2, topics = SpringKafkaApplicationTest.BATCH_TOPIC,
    bootstrapServersProperty = "spring.kafka.bootstrap-servers")
class SpringKafkaApplicationTest {

  static final String BATCH_TOPIC = "batch.t";

  @Autowired
  private Sender sender;

  @Autowired
  private Receiver receiver;

  @Test
  void testReceive() throws Exception {
    for (int i = 0; i < Receiver.COUNT; i++) {
      sender.send(BATCH_TOPIC, "message " + i);
    }

    assertThat(receiver.getLatch().await(10, TimeUnit.SECONDS)).isTrue();

    // no batch is bigger than the configured max-poll-records
    assertThat(receiver.getBatchSizes()).allMatch(size -> size <= 10);
    assertThat(receiver.getBatchSizes().stream().mapToInt(Integer::intValue).sum())
        .isEqualTo(Receiver.COUNT);
  }
}
```

Run the test case by entering the following command at the command prompt in the project root folder (on Windows, use `mvnw` instead of `./mvnw`):

```bash
./mvnw test
```

The result should be 20 messages that are sent to and received from the `batch.t` topic, delivered in two batches of 10 messages (shortened below):

```text
2026-12-14T20:29:07.597+01:00  INFO 9816 --- [-listener-0-C-1] c.codenotfound.kafka.consumer.Receiver   : start of batch receive of 10 messages
2026-12-14T20:29:07.597+01:00  INFO 9816 --- [-listener-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received message='message 0' with partition-offset='1-0'
2026-12-14T20:29:07.598+01:00  INFO 9816 --- [-listener-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received message='message 1' with partition-offset='1-1'
...
2026-12-14T20:29:07.599+01:00  INFO 9816 --- [-listener-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received message='message 9' with partition-offset='1-9'
2026-12-14T20:29:07.599+01:00  INFO 9816 --- [-listener-0-C-1] c.codenotfound.kafka.consumer.Receiver   : end of batch receive
2026-12-14T20:29:07.610+01:00  INFO 9816 --- [-listener-0-C-1] c.codenotfound.kafka.consumer.Receiver   : start of batch receive of 10 messages
2026-12-14T20:29:07.610+01:00  INFO 9816 --- [-listener-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received message='message 10' with partition-offset='1-10'
...
2026-12-14T20:29:07.614+01:00  INFO 9816 --- [-listener-0-C-1] c.codenotfound.kafka.consumer.Receiver   : received message='message 19' with partition-offset='1-19'
2026-12-14T20:29:07.614+01:00  INFO 9816 --- [-listener-0-C-1] c.codenotfound.kafka.consumer.Receiver   : end of batch receive
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.881 s -- in com.codenotfound.kafka.SpringKafkaApplicationTest
[INFO] BUILD SUCCESS
```

> [!NOTE]
> In this run all 20 messages ended up in partition 1 (the first number of the `partition-offset`). Messages that are sent without a key are not necessarily spread evenly over the partitions straight away, so you may see both partitions in your run. A batch only contains records from the partitions the consumer is assigned to, and it can contain records of more than one partition.

This concludes setting up a Spring Kafka batch listener on a Kafka topic.

If you found this sample useful or have a question you would like to ask, [open an issue or start a discussion on GitHub](https://github.com/code-not-found/spring-kafka/issues).
