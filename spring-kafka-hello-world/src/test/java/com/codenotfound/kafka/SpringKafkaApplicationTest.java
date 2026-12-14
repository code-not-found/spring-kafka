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
