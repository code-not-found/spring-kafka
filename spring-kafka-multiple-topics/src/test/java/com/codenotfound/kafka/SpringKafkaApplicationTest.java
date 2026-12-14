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
